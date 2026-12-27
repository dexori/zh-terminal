#!/bin/zsh
set -euo pipefail
ROOT=${0:A:h}
BASE=$HOME/.config/zsh
AUTO=$BASE/zh-auto
STATE=$HOME/.local/state/zh-terminal
mkdir -p "$BASE" "$AUTO" "$STATE"
install -m 600 "$ROOT/src/v9.zsh" "$BASE/chinese-command.zsh"
for f in "$ROOT"/src/*; do
  [[ -f "$f" ]] || continue
  case "$f" in
    */v9.zsh|*/publish9.py|*/build9.py|*/tests9.py|*/verify9.py|*/validate82.py|*/agent9_test.py) continue;;
  esac
  install -m 600 "$f" "$AUTO/$(basename "$f")"
done
printf '%s\n' '已安装中文终端 V1.0.0。请重新打开终端，或执行 source ~/.config/zsh/chinese-command.zsh'
