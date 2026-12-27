# 真实终端录屏

仓库里的 `media/demo.mp4` 是一段真实的 macOS 终端录屏。需要重新录制时，可以按下面的脚本录一段 18–20 秒的视频。画面来自本机终端，输入内容使用平时常见的中文说法，不需要配音。

## 录制前

新开一个终端窗口，进入一个没有私人文件的演示目录。推荐使用 `/tmp/zh-terminal-demo`。仓库已经提供了准备和演示脚本 `demo/run-real-demo.zsh`，也可以手动执行下面的准备命令：

```zsh
mkdir -p /tmp/zh-terminal-demo
cd /tmp/zh-terminal-demo
printf 'hello\n' > notes.txt
printf 'print("hello")\n' > app.py
git init -q
git add .
git -c user.name=Demo -c user.email=demo@example.invalid commit -qm 'demo files'
source ~/.config/zsh/chinese-command.zsh
clear
```

## 录制内容

用 QuickTime Player 的“新建屏幕录制”，只框选终端窗口。运行 `zsh demo/run-real-demo.zsh`，每句输入之间停留一秒，让观众看清中文、命令和耗时。

```text
看一下当前 Git 分支
当前目录有哪些文件
查看当前 Git 状态
```

建议画面顺序如下：

1. 第一段展示 `git branch --show-current` 和本机耗时
2. 第二段展示 `ls -lah` 和本机耗时
3. 第三段展示 `git status --short --branch` 和本机耗时

录制完成后检查画面里没有真实用户名、路径、终端历史或凭据。把文件命名为 `real-terminal-demo.mp4`，再替换 `media/demo.mp4` 和封面图。
