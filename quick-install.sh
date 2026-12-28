#!/bin/zsh
# Keep the whole bootstrap in one function so a truncated pipe cannot run it.
zh_terminal_install() {
  emulate -L zsh
  setopt NO_UNSET PIPE_FAIL
  umask 077
  if [[ $OSTYPE != darwin* || -z ${HOME:-} || $HOME != /* || $HOME == / || ! -d $HOME ]]; then
    print -u2 '请在 macOS 的个人用户环境中运行。'
    return 1
  fi
  if ! /usr/bin/xcode-select -p >/dev/null 2>&1 ||
     ! /usr/bin/python3 -ISB -c 'import sys; sys.exit(sys.version_info < (3, 8))' 2>/dev/null; then
    print -u2 '需要系统 Python 3.8 或更高版本。请运行 xcode-select --install，完成后重试。'
    return 1
  fi
  local tmp
  tmp=$(/usr/bin/mktemp -d "${TMPDIR:-/tmp}/zh-terminal.XXXXXXXX") || return 1
  {
    print '正在从 GitHub 获取 zh-terminal 最新的 main 分支…'
    /usr/bin/curl -q -fsSL --proto '=https' --proto-redir '=https' --retry 2 \
      --connect-timeout 15 --max-time 180 \
      https://codeload.github.com/dexori/zh-terminal/tar.gz/main -o "$tmp/main.tar.gz" || return 1
    /usr/bin/tar -xzf "$tmp/main.tar.gz" -C "$tmp" || return 1
    local repo="$tmp/zh-terminal-main"
    /bin/zsh -fn "$repo/src/v9.zsh" || return 1
    /usr/bin/python3 -ISB "$repo/scripts/quick_install.py" install </dev/null || return 1
    if (( $+commands[codex] )); then
      print '已检测到 Codex CLI。使用 Agent 前请确认已登录。'
    else
      print '未检测到 Codex CLI。本机补全可直接使用，Agent 需要另行安装并登录 Codex CLI。'
    fi
    print '新开一个终端窗口，输入「查看系统版本」并按 Tab。'
  } always {
    /bin/rm -rf -- "$tmp"
  }
}
zh_terminal_install
