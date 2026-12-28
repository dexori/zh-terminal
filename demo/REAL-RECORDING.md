# 录制终端演示

当前的 [GIF](../media/demo.gif) 和 [MP4](../media/demo.mp4) 节选自 Skydive 录制的 macOS 终端。原片的两个片段分别从 28.04 秒和 40.65 秒开始，长度为 6.60 秒和 9 秒。

## 重录

1. 打开新的 Zsh 窗口，执行 `source ~/.config/zsh/chinese-command.zsh`。切换到没有私人文件的演示目录，清屏。
2. 只录制终端窗口。逐句输入下表中的中文，等行内提示出现，按 Tab 采纳。停一下，让观众看清命令，再按回车。
3. 第一组结束后清屏。第二组使用了录制机器上的扩展。若本机缺少相关建议，可在 Git 仓库中演示「查看当前 Git 分支」和「查看当前 Git 状态」。
4. 导出前逐帧检查窗口标题、用户名、文件路径和终端历史。用相同剪辑生成 `media/demo.gif` 和 `media/demo.mp4`，再选一帧同时包含中文和建议的画面作为 `media/demo-poster.png`。

| 输入 | 录屏中的命令 |
| --- | --- |
| 查看系统版本 | `sw_vers` |
| 查看 Python 版本 | `python --version` |
| 查看 Git 版本 | `git --version` |
| 查看 CPU 架构 | `uname -m` |
| 查看当前目录大小 | `du -sh .` |

`run-real-demo.zsh` 仅演示本机规则匹配。要测量交互式 Zsh 的 Tab 响应时间，使用 [measure-tab.py](measure-tab.py)。
