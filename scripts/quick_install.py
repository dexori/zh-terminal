"""Manage only files installed by the zh-terminal quick installer (macOS Python 3.8+)."""
import fcntl
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HOME = Path.home()
BASE = HOME / ".config/zsh"
STATE = HOME / ".local/state/zh-terminal"
RECEIPT = STATE / "quick-install.json"
BEGIN = "# >>> zh-terminal >>>"
END = "# <<< zh-terminal <<<"
PLUGIN = 'source "$HOME/.config/zsh/chinese-command.zsh"'
COMMANDS = '''zh-update() (
  setopt pipefail
  /usr/bin/curl -fsSL https://raw.githubusercontent.com/dexori/zh-terminal/main/quick-install.sh | /bin/zsh
)
zh-uninstall() {
  /usr/bin/python3 -ISB "$HOME/.config/zsh/zh-auto/quick_install.py" uninstall
}'''


def digest(path):
    with path.open("rb") as stream:
        h = hashlib.sha256()
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
        return h.hexdigest()


def replace(target, source):
    """Atomic replacement from a staged file, or removal of a tracked file."""
    if source is None:
        if target.exists():
            target.unlink()
        return
    target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as f:
        tmp = Path(f.name)
    try:
        shutil.copy2(source, tmp)
        os.replace(tmp, target)
    finally:
        tmp.unlink(missing_ok=True)


def stage_package(work):
    # The existing installer is the sole source of the public file list.
    root = Path(__file__).resolve().parents[1]
    subprocess.run(["/bin/zsh", "-f", str(root / "install.sh")], check=True,
                   env={"HOME": str(work), "PATH": "/usr/bin:/bin:/usr/sbin:/sbin"},
                   stdout=subprocess.DEVNULL)
    staged = work / ".config/zsh"
    shutil.copyfile(__file__, staged / "zh-auto/quick_install.py")
    return {str(p.relative_to(staged)): p for p in staged.rglob("*") if p.is_file()}


def configure(rc, record, uninstall):
    data = rc.read_bytes() if rc.exists() else b""
    previous = record.get("block", "").encode()
    if previous and data.count(previous) == 1:
        before, after = data.split(previous, 1)
    elif BEGIN.encode() in data or END.encode() in data:
        raise ValueError(f"{rc} 的 zh-terminal 配置段已被修改，请先检查标记之间的内容。")
    else:
        before, after = data, b""
    if uninstall:
        if after and before and not before.endswith(b"\n"):
            before += b"\n"
        return before + after
    # Recognize existing manual source lines, including dot syntax and quoted paths.
    manual = re.search(rb"""(?m)^[ \t]*(?:source|\.)[ \t]+["']?(?:~|\$HOME|\$\{HOME\})/\.config/zsh/chinese-command\.zsh["']?[ \t]*(?:#.*)?$""", before + after)
    lines = [BEGIN]
    if not manual:
        lines.append("(( $+functions[zh-skills] )) || " + PLUGIN)
    lines.extend([COMMANDS, END, ""])
    block = "\n".join(lines)
    if before and not before.endswith(b"\n"):
        block = "\n" + block
    record["block"] = block
    return before + block.encode() + after


def manage(work, uninstall):
    if uninstall and not RECEIPT.exists():
        print("未找到快捷安装记录，无需卸载。")
        return
    rc = (Path(os.environ.get("ZDOTDIR") or HOME) / ".zshrc").resolve()
    record = json.loads(RECEIPT.read_text()) if RECEIPT.exists() else {
        "rc": str(rc), "new_rc": not rc.exists(), "files": {}}
    if not uninstall and str(rc) != record["rc"]:
        raise ValueError("ZDOTDIR 与首次安装不同，请在原环境中更新。")
    rc = Path(record["rc"])
    new_rc = configure(rc, record, uninstall)
    package = {} if uninstall else stage_package(work)
    files = record["files"]
    added = set(package) - set(files)
    changes = {}
    for name in sorted(set(files) | set(package)):
        target = BASE / name
        if Path(name).is_absolute() or ".." in Path(name).parts or target.is_symlink():
            raise ValueError(f"无法安全替换 {target}")
        current = digest(target) if target.exists() else None
        if name in package:
            wanted = digest(package[name])
            if wanted != current or name in added:
                changes[target] = package[name]
            files.setdefault(name, {"original": None})["installed"] = wanted
        else:
            entry = files.pop(name)
            if current != entry["installed"]:
                print(f"保留手动更改：{target}")
                continue
            source = Path(entry["original"]) if entry["original"] else None
            if source is not None and not source.is_file():
                raise ValueError(f"缺少原始备份：{source}")
            changes[target] = source

    if new_rc != (rc.read_bytes() if rc.exists() else b""):
        staged_rc = work / "zshrc"
        staged_rc.write_bytes(new_rc)
        if rc.exists():
            shutil.copymode(rc, staged_rc)
        changes[rc] = None if uninstall and record["new_rc"] and not new_rc else staged_rc

    if not changes and not uninstall and RECEIPT.exists() and json.loads(RECEIPT.read_text()) == record:
        print("已是最新版本，现有配置未变。")
        return

    originals = {}
    backup = None
    for target in changes:
        originals[target] = None
        if target.exists():
            if uninstall:
                folder = work / "rollback"
            else:
                if backup is None:
                    backup = Path(tempfile.mkdtemp(prefix="backup-", dir=STATE))
                folder = backup
            dest = folder / (".zshrc" if target == rc else target.relative_to(BASE))
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(target, dest)
            originals[target] = dest
            if target != rc:
                name = str(target.relative_to(BASE))
                if name in added:
                    files[name]["original"] = str(dest)

    if backup:
        print(f"备份已保存至 {backup}")
    staged_record = work / "receipt"
    staged_record.write_text(json.dumps(record, ensure_ascii=False, indent=2))
    applied = []
    try:
        for target, source in changes.items():
            replace(target, source)
            applied.append(target)
        replace(RECEIPT, None if uninstall else staged_record)
    except BaseException:
        for target in reversed(applied):
            replace(target, originals[target])
        raise
    if uninstall:
        print("已撤销快捷安装，保留学习记录和备份。请新开终端窗口。")
    else:
        print(f"已安装 zh-terminal，自动加载配置位于 {rc}。")
        print("升级用 zh-update，卸载用 zh-uninstall。")


if __name__ == "__main__":
    if sys.argv[1:] not in (["install"], ["uninstall"]):
        sys.exit("usage: quick_install.py install|uninstall")
    os.umask(0o077)
    try:
        STATE.mkdir(mode=0o700, parents=True, exist_ok=True)
        with (STATE / "quick-install.lock").open("a") as lock, tempfile.TemporaryDirectory() as tmp:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            manage(Path(tmp), sys.argv[1] == "uninstall")
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"zh-terminal 操作失败：{error}")
