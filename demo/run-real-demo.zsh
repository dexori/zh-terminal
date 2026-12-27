#!/bin/zsh
set -e
zmodload zsh/datetime
source "$HOME/.config/zsh/chinese-command.zsh"

work=/tmp/zh-terminal-demo
mkdir -p "$work"
cd "$work"
printf 'hello\n' > notes.txt
printf 'print("hello")\n' > app.py
if [[ ! -d .git ]]; then
  git init -q
  git config user.name Demo
  git config user.email demo@example.invalid
  git add notes.txt app.py
  git commit -qm 'demo files'
fi

clear
printf '\e]0;zh-terminal v1.0\a'
print 'zh-terminal v1.0 · 本机终端演示'
print ''

run_query() {
  local q=$1 reply='' start end elapsed ch
  start=$EPOCHREALTIME
  _zh_local "$q"
  end=$EPOCHREALTIME
  elapsed=$(awk -v s="$start" -v e="$end" 'BEGIN { printf "%.2f", (e-s)*1000 }')
  print -n '➜ '
  for ch in ${(s::)q}; do print -n "$ch"; sleep 0.025; done
  print ''
  print "命令  $reply"
  print "耗时  ${elapsed} ms"
  print ''
}

run_query '看一下当前 Git 分支'
run_query '当前目录有哪些文件'
run_query '查看当前 Git 状态'
print '以上结果来自本机 zh-terminal，没有调用云端模型。'
sleep 18
