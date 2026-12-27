#!/usr/bin/env python3
"""A bounded, one-step-at-a-time terminal agent.

The model proposes one argv-safe command. The command is shown to the user,
validated locally, and only then executed. Its result is fed back for the next
step. This intentionally does not provide a shell to the model.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

MAX_OUTPUT = 5000
MAX_STEPS = 8
SAFE_RISK = {"read", "inspect"}
CONTROL = re.compile(r"[\x00-\x1f\x7f]")
DENY_EXEC = {
    "sudo", "su", "doas", "eval", "exec", "env", "xargs",
    "bash", "zsh", "sh", "fish", "osascript", "perl", "ruby",
}
DENY_WORDS = re.compile(
    r"(?i)(^|/)(rm|rmdir|kill|killall|pkill|chmod|chown|mount|umount|"
    r"shutdown|reboot|diskutil)$"
)
SENSITIVE = re.compile(
    r"(?i)(\.ssh|\.aws|\.gnupg|\.env(?:\b|[./])|password|passwd|secret|token|"
    r"api[_-]?key|private[_-]?key|credentials|cookie)"
)


def fail(message: str, code: int = 1) -> int:
    print(message, file=sys.stderr)
    return code


def event(label: str, detail: str = "") -> None:
    """Show a safe progress summary, never the model's hidden chain of thought."""
    suffix = f" · {detail}" if detail else ""
    print(f"Agent · {label}{suffix}", flush=True)


def clean_output(value: str) -> str:
    value = value.replace("\x00", "")
    if len(value) > MAX_OUTPUT:
        return value[:MAX_OUTPUT] + "\n[输出已截断]"
    return value


def read_terminal(prompt: str) -> str:
    """Read from the controlling terminal when ZLE owns stdin."""
    if sys.stdin.isatty():
        return input(prompt)
    try:
        with open('/dev/tty', 'r+', encoding='utf-8', errors='replace', buffering=1) as tty:
            tty.write(prompt)
            tty.flush()
            return tty.readline()
    except (OSError, EOFError):
        return ''


def machine_context() -> dict[str, str]:
    """Facts the agent can read locally without asking the user."""
    facts = {
        "os": platform.system(),
        "os_release": platform.release(),
        "architecture": platform.machine(),
        "python": platform.python_version(),
        "shell": os.environ.get("SHELL", ""),
        "cwd": os.getcwd(),
    }
    if platform.system() == "Darwin":
        try:
            proc = subprocess.run(["sw_vers", "-productVersion"], capture_output=True,
                                  text=True, timeout=3, check=False)
            if proc.returncode == 0:
                facts["macos"] = proc.stdout.strip()
        except OSError:
            pass
    tools = {}
    for name in ("brew", "conda", "mamba", "micromamba", "python3", "pip3", "uv", "docker"):
        path = shutil.which(name)
        if path:
            tools[name] = path
    facts["available_tools"] = json.dumps(tools, ensure_ascii=False, sort_keys=True)
    return facts


def validate_command(command: object, risk: object) -> tuple[list[str] | None, str]:
    if not isinstance(command, str) or not command.strip():
        return None, "模型没有提供单条命令"
    if CONTROL.search(command) or len(command) > 500:
        return None, "命令包含控制字符或过长内容"
    if SENSITIVE.search(command):
        return None, "命令可能读取凭据或敏感文件"
    if any(ch in command for ch in ";|&><`$()"):
        return None, "Agent 只允许无 shell 拼接的单条命令"
    try:
        argv = shlex.split(command, posix=True)
    except ValueError:
        return None, "命令引号不完整"
    if not argv or len(argv) > 80:
        return None, "命令参数数量不合理"
    executable = os.path.basename(argv[0])
    if executable in DENY_EXEC or DENY_WORDS.search(argv[0]):
        return None, "命令涉及 shell、提权或高风险系统操作"
    if executable in {"python", "python3", "node", "git"} and any(
        x in {"-c", "--exec", "-e"} for x in argv[1:]
    ):
        return None, "禁止通过解释器参数执行内嵌脚本"
    if risk not in {"read", "inspect", "write", "network", "destructive"}:
        return None, "模型给出的风险级别无效"
    if not shutil.which(argv[0]) and not os.path.isabs(argv[0]):
        return None, f"当前 PATH 找不到命令 {argv[0]}"
    return argv, ""


def model_call(goal: str, history: list[dict], model: str | None) -> dict:
    cli = shutil.which("codex")
    if not cli:
        raise RuntimeError("未找到 codex，无法启动 Agent")
    with tempfile.TemporaryDirectory(prefix="zh-agent.") as tmp:
        answer = Path(tmp) / "answer"
        route: list[str] = []
        profile = os.environ.get("ZH_PROFILE")
        selected = model or os.environ.get("ZH_MODEL")
        if profile:
            route += ["--profile", profile]
        if selected:
            route += ["--model", selected]
        facts = machine_context()
        prompt = (
            "你是 macOS Zsh 终端任务 Agent。只提出下一步，不直接执行。"
            "必须只输出一行 JSON，禁止 Markdown、代码块和额外文字。"
            "JSON 类型只能是 step、ask、done、fail。"
            "step 必须含 command、purpose、risk、verify。command 必须是单条命令，"
            "不能含管道、分号、重定向、命令替换、shell -c、提权或内嵌脚本。"
            "risk 只能是 read、inspect、write、network、destructive。"
            "purpose 和 verify 只写简短的可展示状态摘要，不输出隐藏思考过程。"
            "涉及写入、删除、安装、下载、上传、重命名、启动应用或网络请求时标为 write、"
            "network 或 destructive。缺少目标、路径或参数时输出 ask。"
            "完成目标时输出 done。不要索取密码、令牌或密钥。"
            "必须继承原始目标和已经确认的用户选择，不能因为下一轮而忘记前文。"
            "本机事实已经自动提供，涉及芯片、系统版本、当前目录和可用工具时不要询问用户，"
            "直接使用这些事实或提出只读检查。发现 conda、brew 或其他目标工具已经存在时，"
            "先检查版本和安装来源，避免重复下载或覆盖已有安装，除非用户明确要求重装。\n"
            f"原始目标：{goal}\n"
            f"本机事实：{json.dumps(facts, ensure_ascii=False, sort_keys=True)}\n"
            f"历史：{json.dumps(history[-16:], ensure_ascii=False)}"
        )
        proc = subprocess.run(
            [cli, "exec", *route, "--ephemeral", "--skip-git-repo-check", "-C", os.getcwd(),
             "-s", "read-only", "--disable", "shell_tool", "--disable", "apps",
             "--disable", "hooks", "--disable", "plugins", "--no-subagents",
             "-c", "mcp_servers.node_repl.enabled=false", "-c", "notify=[]",
             "--no-read-memories", "--web-search", "disabled", "--effort", "low",
             "--color", "never", "-o", str(answer), "-"],
            input=prompt, text=True, stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE, timeout=45,
        )
        if proc.returncode:
            err = proc.stderr.lower()
            if "usage" in err or "quota" in err or "额度" in err:
                raise RuntimeError("Codex 额度或服务暂不可用")
            raise RuntimeError(f"Codex 请求失败，退出码 {proc.returncode}")
        raw = answer.read_text(encoding="utf-8").strip()
        if not raw or "\n" in raw or len(raw) > 2000:
            raise RuntimeError("Agent 返回不是单行 JSON")
        try:
            result = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise RuntimeError("Agent 返回的 JSON 无效") from exc
        if not isinstance(result, dict) or result.get("type") not in {"step", "ask", "done", "fail"}:
            raise RuntimeError("Agent 返回了未知的步骤类型")
        return result


def ask_confirmation(command: str, purpose: str, risk: str) -> bool:
    print(f"\n[{risk}] {purpose}")
    print(f"$ {command}")
    answer = read_terminal("执行这一步？[y/N] ").strip().lower()
    return answer in {"y", "yes"}


def run_agent(goal: str, max_steps: int, auto_read: bool, model: str | None) -> int:
    history: list[dict] = []
    for index in range(1, max_steps + 1):
        event(f"步骤 {index}/{max_steps}", "正在让 Codex 判断下一步")
        result = None
        for attempt in range(2):
            try:
                result = model_call(goal, history, model)
                break
            except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
                message = str(exc)
                if attempt == 0 and "额度" not in message and "认证" not in message:
                    event("短暂失败", "准备重试一次")
                    time.sleep(1.0)
                    continue
                return fail(f"Agent 暂停：{exc}")
        if result is None:
            return fail("Agent 没有得到下一步")
        kind = result["type"]
        if kind == "ask":
            question = result.get("question")
            if not isinstance(question, str) or not question.strip():
                return fail("Agent 需要补充信息，但没有给出有效问题")
            facts = machine_context()
            if re.search(r"Apple|Intel|芯片|架构|型号|系统版本|当前目录|工作目录|路径", question, re.I):
                answer = (
                    f"系统={facts.get('os')}，macOS={facts.get('macos', '未知')}，"
                    f"架构={facts.get('architecture')}，当前目录={facts.get('cwd')}，"
                    f"可用工具={facts.get('available_tools')}"
                )
                event("自动补充本机事实", answer)
                history.append({"type": "ask", "question": question, "answer": answer,
                                "source": "local_machine_context"})
                continue
            event("等待补充信息", question)
            try:
                answer = read_terminal("请输入补充信息（直接回车取消）：").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nAgent 已取消。")
                return 130
            if not answer:
                print("Agent 已取消。")
                return 130
            if answer.lower() in {"cancel", "取消", "退出", "quit", "exit"}:
                print("Agent 已取消。")
                return 130
            history.append({"type": "ask", "question": question, "answer": answer})
            continue
        if kind == "done":
            event("流程完成", result.get('summary', '任务完成'))
            return 0
        if kind == "fail":
            return fail(f"Agent 无法继续：{result.get('reason', '未知原因')}")
        command = result.get("command")
        purpose = result.get("purpose", "执行下一步")
        risk = result.get("risk")
        verify = result.get("verify", "检查命令退出结果")
        argv, error = validate_command(command, risk)
        if argv is None:
            history.append({"step": index, "status": "rejected", "reason": error})
            event("安全层拒绝步骤", error)
            print(f"Agent 步骤被本地安全层拒绝：{error}", file=sys.stderr)
            continue
        event("计划", f"{purpose} · 风险={risk} · 验证={verify}")
        if risk in SAFE_RISK and auto_read:
            print(f"$ {command}", flush=True)
            confirmed = True
        else:
            confirmed = ask_confirmation(command, purpose, risk)
        if not confirmed:
            history.append({"step": index, "status": "cancelled", "command": command})
            print("Agent 已取消当前步骤。")
            return 130
        try:
            proc = subprocess.run(argv, cwd=os.getcwd(), text=True,
                                  capture_output=True, timeout=90)
            output = clean_output((proc.stdout or "") + (proc.stderr or ""))
        except subprocess.TimeoutExpired as exc:
            proc = None
            output = clean_output((exc.stdout or "") + (exc.stderr or "") + "\n[步骤超时]")
        rc = 124 if proc is None else proc.returncode
        event("执行结果", f"退出码={rc}")
        if output:
            print(output, end="" if output.endswith("\n") else "\n")
        history.append({"step": index, "command": command, "verify": verify,
                        "status": "ok" if rc == 0 else "failed", "exit_code": rc,
                        "output": output})
        event("反馈", "把结果交回 Codex，继续判断")
    return fail(f"Agent 达到最多 {max_steps} 步，已停止。")


def main() -> int:
    parser = argparse.ArgumentParser(prog="zh-agent")
    parser.add_argument("goal", nargs="+", help="要完成的目标")
    parser.add_argument("--max-steps", type=int, default=8)
    parser.add_argument("--yes-readonly", action="store_true",
                        help="兼容旧参数，自动确认只读步骤")
    parser.add_argument("--confirm-readonly", action="store_true",
                        help="只读步骤也逐步确认")
    parser.add_argument("--model")
    args = parser.parse_args()
    if not 1 <= args.max_steps <= MAX_STEPS:
        return fail(f"--max-steps 必须在 1 到 {MAX_STEPS} 之间")
    if os.environ.get("ZH_AGENT", "1") == "0":
        return fail("Agent 已通过 ZH_AGENT=0 关闭")
    auto_read = args.yes_readonly or not args.confirm_readonly
    return run_agent(" ".join(args.goal), args.max_steps, auto_read, args.model)


if __name__ == "__main__":
    raise SystemExit(main())
