# zh-terminal · Zsh 中文命令补全

在 macOS 终端里输入中文，按 <kbd>Tab</kbd> 补全命令。常用查询在本机就能匹配，无需等待模型回复。

![输入「查看当前 Git 分支」，按 Tab 补全为 git branch --show-current](docs/assets/tab.jpg)

按完 Tab，命令还在编辑行里。直接回车就能看到分支名，想复制到剪贴板就接上 `| pbcopy` 再回车。

本机实测 100 次，从按下 Tab 到 Zsh 返回 `git branch --show-current`，中位耗时 **1.06 毫秒**。[查看测速方法和原始数据](docs/BENCHMARK.md)

## 终端实录

![在 macOS 终端用中文查询系统、Python 和 Git 版本，再查看 CPU 架构和目录大小](media/demo.gif)

[下载 MP4](media/demo.mp4) · 15.6 秒，原速。最后两条查询用到了录制机器的本地扩展和语义匹配，新安装时可能没有相同的建议。

## 安装

需要 macOS、Zsh 和 Git。使用 Agent 时还需要安装并登录 Codex CLI。

```zsh
git clone https://github.com/dexori/zh-terminal.git
cd zh-terminal
./install.sh
source ~/.config/zsh/chinese-command.zsh
```

安装脚本会写入 `~/.config/zsh/`。要让新窗口也能使用，在 `~/.zshrc` 中加入上面的 `source` 行。

在刚克隆的仓库里试试下面几句。按 <kbd>Tab</kbd> 后可以改参数，按 <kbd>Enter</kbd> 执行，按 <kbd>Ctrl</kbd> + <kbd>C</kbd> 取消。

| 输入 | 补全后的命令 |
| --- | --- |
| 查看当前 Git 分支 | `git branch --show-current` |
| 查看当前 Git 状态 | `git status --short --branch` |
| 谁占用了 3000 端口 | `lsof -nP -i :3000` |
| 当前目录有哪些文件 | `ls -lah` |

## 需要检查整个项目时

同样是查 Git 状态，如果还要读项目文档、找测试入口、跑测试，可以直接把这几步交给 Codex。

```zsh
zh-agent "检查当前 Git 状态，按 README 运行测试，列出失败的用例"
```

Agent 从当前目录开始工作。多步请求和部分本机无法匹配的输入也会自动转给 Codex。默认使用 `workspace-write` 沙箱，并要求 Agent 在安装、删除、覆盖或修改配置前先征得确认。可按 <kbd>Ctrl</kbd> + <kbd>C</kbd> 停止，或在另一个终端运行 `zh-agent-stop`。

## 本机记录与隐私

符合条件的成功命令会保存在 `~/.local/state/zh-terminal/`，以后在相似场景里可以再次建议。运行 `zh-skills` 查看记录，用 `zh-skills disable 编号` 停用某条建议。

只想试本机补全时，可在当前窗口运行以下命令，关闭云端建议和自动转交。手动运行 `zh-agent` 仍会调用 Codex。

```zsh
export ZH_CLOUD=0 ZH_AGENT_AUTO=0
```

## v1.0 测试与反馈

在 95 条独立盲测中，36 条与预期命令完全一致，2 条给出了不同的命令，57 条没有建议。[查看测试结果](docs/BENCHMARK.md) · [逐条核对](data/blind9.tsv)

遇到误匹配，欢迎提交脱敏后的中文原句、实际建议和期望命令。

[常见问题](docs/FAQ.md) · [工作原理](docs/ARCHITECTURE.md) · [参与贡献](CONTRIBUTING.md) · [更新记录](CHANGELOG.md) · [MIT License](LICENSE)
