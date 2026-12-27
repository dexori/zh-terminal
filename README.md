# zh-terminal v1.0.0

> 中文优先、本地优先、由 Codex Agent 接管复杂任务的 Zsh 终端助手。

[![Version](https://img.shields.io/badge/version-1.0.0-2563eb)](CHANGELOG.md) [![License](https://img.shields.io/badge/license-MIT-22c55e)](LICENSE) [![Platform](https://img.shields.io/badge/platform-macOS%20%7C%20Zsh-f59e0b)](docs/FAQ.md)

**一句话介绍** 你用中文描述目标。已有能力在本地毫秒级响应，未知任务交给 Codex 原生 Agent，自主检查、规划、执行、验证和修复。

## 30 秒体验

```zsh
git clone <your-repository-url>
cd zh-terminal
./install.sh
source ~/.config/zsh/chinese-command.zsh

# 本地快速路径
zh-skills predict "查看当前 Git 分支"

# 复杂任务进入 Codex Agent
zh-agent "检查项目状态并运行测试"
```

![Architecture](docs/assets/architecture.svg)

## 为什么做这个项目

普通的自然语言终端工具通常只负责生成一条命令。zh-terminal 把本地快速匹配、个人执行经验和成熟 Agent 组合起来。常见任务不必等待模型，陌生任务可以继续交给 Agent，执行结果还能沉淀为下一次的本地经验。

## 核心能力

- 中文输入后按 Tab 预览，回车执行
- 本地主题库覆盖文件、Git、进程、Python、Conda、Docker、ROS、媒体等任务
- 12,024 个主题组合和 601,200 条组合表达
- 成功执行后沉淀个人经验，失败技能可停用
- 本地无法确定的请求统一进入 Codex 原生 Agent
- Agent 可以检查环境、调用工具、执行、验证和修复
- 安装、删除、下载和配置变更保留审批
- `Ctrl-C` 或 `zh-agent-stop` 可停止 Agent

## 适合谁

- 经常在 macOS 终端中使用中文描述任务的人
- 需要把文件、Git、开发环境和工程工具串起来的人
- 希望保留本地速度，同时拥有 Agent 多步骤执行的人
- 想研究“真实执行反馈如何沉淀为本地能力”的开发者

## 测试与边界

![Benchmark](docs/assets/benchmark.svg)

| 测试 | 结果 |
|---|---:|
| 本地路由回归 | 220 / 220 |
| 模拟模型协议 | 13 / 13 |
| V8.2 组合回归 | 482 条全部通过 |
| V8.2 参数回归 | 2,580 条全部通过 |
| 独立盲测完整命中 | V8.2 为 1/95，V9 为 36/95 |

盲测使用严格命令字符串匹配。给出命令后的 V9 精确率为 36/38。主题规模不等于真实命中率，未知表达仍可能无建议或误配。项目保留审批和停止机制，不承诺自动完成所有任务。

详细数据见 [Benchmark](docs/BENCHMARK.md)，架构见 [Architecture](docs/ARCHITECTURE.md)，发布计划见 [Launch guide](docs/LAUNCH.md)。

想帮助项目扩大覆盖面，可以先看 [发布与引流执行方案](docs/GROWTH.md)，再提交一个脱敏失败问法。

## 安全与隐私

默认使用 Codex `workspace-write` 沙箱和用户审批。公开版不包含用户学习数据库、终端历史、个人路径、API 凭据和旧版本备份。执行前请核对目标、路径和影响范围。

## 参与项目

欢迎提交新的测试问法、失败案例、主题配方和 macOS 兼容性反馈。请先阅读 [CONTRIBUTING](CONTRIBUTING.md) 和 [FAQ](docs/FAQ.md)。

## License

MIT License。
