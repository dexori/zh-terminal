# zh-terminal · Zsh 中文命令补全

在 macOS 终端里输入中文，按 <kbd>Tab</kbd> 补全命令。常用查询在本机就能匹配，无需等待模型回复。

## 一键安装

```zsh
curl -fsSL https://raw.githubusercontent.com/dexori/zh-terminal/main/quick-install.sh | zsh
```

新开一个终端窗口，输入「查看系统版本」，按 <kbd>Tab</kbd> 补全为 `sw_vers`，按回车查看结果。

[安装脚本](quick-install.sh) · [升级、卸载与手动安装](#安装说明)

## 终端实录

![在 macOS 终端用中文查询系统、Python 和 Git 版本，再查看 CPU 架构和目录大小](media/demo.gif)

15.6 秒原速实录，动图在本页循环播放。最后两条查询用到了录制机器的本地扩展和语义匹配，新安装时可能没有相同的建议。

## 补全后还能继续编辑

![输入「查看当前 Git 分支」，按 Tab 补全为 git branch --show-current](docs/assets/tab.jpg)

按完 Tab，命令还在编辑行里。直接回车就能看到分支名，想复制到剪贴板就接上 `| pbcopy` 再回车。

本机实测 100 次，从按下 Tab 到 Zsh 返回 `git branch --show-current`，中位耗时 **1.06 毫秒**。[查看测速方法和原始数据](docs/BENCHMARK.md)

## 安装说明

需要 macOS、Zsh 和系统 Python 3.8 以上版本。若缺少命令行开发工具，请运行 `xcode-select --install`。本机补全无需 Codex。使用 Agent 时请安装并登录 Codex CLI。

一键安装会下载 `main` 分支的最新代码，将插件装到 `~/.config/zsh/`，并在 `~/.zshrc` 中添加自动加载配置。如果设置了 `ZDOTDIR`，则使用该目录下的 `.zshrc`。被替换的文件会先备份到 `~/.local/state/zh-terminal/backup-*/`。[查看配置和备份逻辑](scripts/quick_install.py)

| 一键安装后 | 命令 |
| --- | --- |
| 更新到最新的 `main`，新开窗口生效 | `zh-update` |
| 撤销一键安装，保留学习记录和备份 | `zh-uninstall` |

<details>
<summary>手动安装（需要 Git）</summary>


```zsh
git clone https://github.com/dexori/zh-terminal.git
cd zh-terminal
./install.sh
source ~/.config/zsh/chinese-command.zsh
```

安装脚本会写入 `~/.config/zsh/`。要让新窗口也能使用，在 `~/.zshrc` 中加入上面的 `source` 行。

</details>

## 常用命令

在 Git 仓库里试试下面几句。按 <kbd>Tab</kbd> 后可以改参数，按 <kbd>Enter</kbd> 执行，按 <kbd>Ctrl</kbd> + <kbd>C</kbd> 取消。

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
