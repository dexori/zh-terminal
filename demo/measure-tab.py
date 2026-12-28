"""Time the Zsh Tab preview in a clean pseudo-terminal. Never accept a suggestion."""
import os
import pty
import select
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CASES = [
    ("查看系统版本", "sw_vers"),
    ("查看当前 Git 分支", "git branch --show-current"),
    ("查看 Git 版本", "git --version"),
]


def receive(fd, marker):
    end = time.monotonic() + 3
    data = bytearray()
    while marker not in data:
        if not select.select([fd], [], [], max(0, end - time.monotonic()))[0]:
            raise TimeoutError(f"Expected {marker!r}, got {data[-240:]!r}")
        data.extend(os.read(fd, 4096))
    return data


def preview(env, query, command):
    pid, fd = pty.fork()
    if pid == 0:
        os.chdir(env["HOME"])
        os.execve("/bin/zsh", ["zsh", "-di"], env)
    try:
        receive(fd, b"bench> ")
        os.write(fd, query.encode())
        receive(fd, query.encode())
        start = time.perf_counter_ns()
        os.write(fd, b"\t")
        receive(fd, command.encode())
        return (time.perf_counter_ns() - start) / 1e6
    finally:
        os.close(fd)
        os.waitpid(pid, 0)


def measure(home):
    env = dict(HOME=home, PATH="/usr/bin:/bin:/usr/sbin:/sbin", LANG="en_US.UTF-8",
               TERM="xterm-256color", ZH_CLOUD="0", ZH_AGENT_AUTO="0", ZH_INLINE="0")
    subprocess.run([ROOT / "install.sh"], env=env, check=True, stdout=subprocess.DEVNULL)
    (Path(home) / ".zshrc").write_text(
        "stty columns 160 rows 30\nsource ~/.config/zsh/chinese-command.zsh\nPROMPT='bench> '\n"
    )
    samples = {q: [] for q, _ in CASES}
    print("sample", *samples, sep="\t")
    for n in range(1, 101):
        for query, command in CASES:
            samples[query].append(preview(env, query, command))
        print(n, *(f"{row[-1]:.6f}" for row in samples.values()), sep="\t")
    for query, command in CASES:
        ms = sorted(samples[query])
        print(f"{query}  {command}  n={len(ms)}  median={statistics.median(ms):.2f} ms"
              f"  P95={ms[94]:.2f} ms", file=sys.stderr)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as home:
        measure(home)
