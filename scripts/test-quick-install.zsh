#!/bin/zsh -f
# Never use the caller's home or connect to the network.
set -eu
root=${0:A:h:h}
testdir=$(mktemp -d)
trap 'rm -rf -- "$testdir"' EXIT
export HOME="$testdir/test home" PATH=/usr/bin:/bin:/usr/sbin:/sbin
unset ZDOTDIR
mkdir -p "$HOME"
install_quick() { /usr/bin/python3 -ISB "$root/scripts/quick_install.py" install }
check() { "$@" || { print -u2 "检查失败：$*"; exit 1; } }
plugin=$HOME/.config/zsh/chinese-command.zsh
state=$HOME/.local/state/zh-terminal
rc=$HOME/.zshrc
install_quick
check cmp "$root/src/v9.zsh" "$plugin"
check test ! -e "$state/skills.sqlite3"
check /bin/zsh -dic '(( $+functions[zh-update] && $+functions[zh-uninstall] )) && _zh_local "查看系统版本" && [[ $reply == sw_vers ]]'
cp "$rc" "$testdir/first"
install_quick
check cmp "$rc" "$testdir/first"
print 'preserve' > "$state/skills.sqlite3"
print '# user edits' >> "$rc"
check /bin/zsh -dic 'zh-uninstall'
check test "$(<"$rc")" = '# user edits'
check test ! -f "$plugin"
check grep -q preserve "$state/skills.sqlite3"

# A manual installation, a custom startup directory and a symlinked dotfile.
export ZDOTDIR="$HOME/dot files"
mkdir "$ZDOTDIR"
ln -s "$rc" "$ZDOTDIR/.zshrc"
print 'source "$HOME/.config/zsh/chinese-command.zsh"' >> "$rc"
cp "$rc" "$testdir/manual"
print '# previous version' > "$plugin"
install_quick
check test "$(grep -c 'chinese-command.zsh' "$rc")" = 1
print '# simulated older installation' > "$plugin"
install_quick
check cmp "$plugin" "$root/src/v9.zsh"
check /bin/zsh -dic 'zh-uninstall'
check grep -q 'previous version' "$plugin"
check cmp "$rc" "$testdir/manual"
check test -L "$ZDOTDIR/.zshrc"
check test -f "$state/skills.sqlite3"
print 'Quick install checks passed.'
