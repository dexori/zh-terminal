# zh-terminal v1.0.0

> 在终端里直接说中文。简单命令本机处理，复杂任务交给 Codex。

[![Version](https://img.shields.io/badge/version-1.0.0-2563eb)](CHANGELOG.md) [![License](https://img.shields.io/badge/license-MIT-22c55e)](LICENSE) [![Platform](https://img.shields.io/badge/platform-macOS%20%7C%20Zsh-f59e0b)](docs/FAQ.md)

你可以直接在终端里说“看一下当前 Git 分支”。能在本机完成的请求立即给出命令。安装、下载、修复这类需要连续几步的任务交给 Codex Agent 处理，执行成功后还能留下可复用的本地经验。

## 30 秒体验

```zsh
git clone https://github.com/dexori/zh-terminal.git
cd zh-terminal
./install.sh
source ~/.config/zsh/chinese-command.zsh

# 本地快速路径
zh-skills predict "查看当前 Git 分支"

# 复杂任务进入 Codex Agent
zh-agent "检查项目状态并运行测试"
```

![Architecture](docs/assets/architecture.svg)

## 先看一段演示

![终端演示](media/demo.gif)

<video controls poster="media/demo-poster.png" src="media/demo.mp4" width="960"></video>

[播放 15 秒终端演示](media/demo.mp4)

![Demo poster](media/demo-poster.png)

## 为什么做这个项目

我不想每次把中文需求复制到聊天窗口，再把命令贴回终端。这个项目把两个步骤放回终端。熟悉的事情直接处理，需要检查环境或连续执行几步的事情交给 Codex。成功执行过的做法会留在本机，下一次可以少走一步。

## 核心能力

- 中文输入后按 Tab 预览，回车执行
- 本地主题库覆盖文件、Git、进程、Python、Conda、Docker、ROS、媒体等任务
- 12,024 个主题组合和 601,200 条组合表达
- 成功执行后保留本地经验，失败技能可以停用
- 本地无法确定的请求统一进入 Codex 原生 Agent
- Agent 可以检查环境、调用工具、执行、验证和修复
- 安装、删除、下载和配置变更保留审批
- `Ctrl-C` 或 `zh-agent-stop` 可停止 Agent

## 适合谁

- 经常在 macOS 终端中使用中文描述任务的人
- 需要把文件、Git、开发环境和工程工具串起来的人
- 希望保留本地速度，同时拥有 Agent 多步骤执行的人
- 想看看一次成功执行怎样变成下次可复用经验的开发者

## 测试与边界

![Benchmark](docs/assets/benchmark.svg)

| 测试 | 结果 |
|---|---:|
| 本地路由回归 | 220 / 220 |
| 模拟模型协议 | 13 / 13 |
| 组合回归 | 482 条全部通过 |
| 参数回归 | 2,580 条全部通过 |
| 独立盲测完整命中 | 旧版基线 1/95，v1.0 为 36/95 |

盲测使用严格命令字符串匹配。给出命令后的 v1.0 精确率为 36/38。主题规模不等于真实命中率，未知表达仍可能无建议或误配。项目保留审批和停止机制，不承诺自动完成所有任务。

详细数据见 [Benchmark](docs/BENCHMARK.md)，架构见 [Architecture](docs/ARCHITECTURE.md)，发布计划见 [Launch guide](docs/LAUNCH.md)。

想帮助项目扩大覆盖面，可以先看 [发布与引流执行方案](docs/GROWTH.md)，再提交一个脱敏失败问法。

## 安全与隐私

默认使用 Codex `workspace-write` 沙箱和用户审批。公开版不包含用户学习数据库、终端历史、个人路径、API 凭据和旧版本备份。执行前请核对目标、路径和影响范围。

## 参与项目

欢迎提交新的测试问法、失败案例、主题配方和 macOS 兼容性反馈。请先阅读 [CONTRIBUTING](CONTRIBUTING.md) 和 [FAQ](docs/FAQ.md)。

## License

MIT License。
