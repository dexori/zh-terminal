# zh-terminal v1.0.0

中文优先、本地学习、Codex Agent 分流的 Zsh 终端助手。

项目保留本地快速路径。无法确定的请求统一交给 Codex 原生 Agent，由 Agent 自己检查环境、规划步骤、调用工具、执行、验证和修复。

## Highlights

- 中文输入后按 Tab 预览，回车执行
- 本地主题库覆盖文件、Git、进程、Python、Conda、Docker、ROS、媒体等任务
- 12,024 个主题组合和 601,200 条组合表达
- 成功执行后沉淀个人经验，失败技能可停用
- Codex 原生 Agent 负责多步骤工作流
- 安装、删除、下载和配置变更保留审批
- `Ctrl-C` 或 `zh-agent-stop` 可停止 Agent

![Architecture](docs/assets/architecture.svg)

## Quick start

```zsh
git clone <your-repository-url>
cd zh-terminal
./install.sh
source ~/.config/zsh/chinese-command.zsh

# 本地快速任务
zh-skills predict "查看当前 Git 分支"

# 复杂任务进入 Codex 原生 Agent
zh-agent "检查项目状态并运行测试"
```

需要本机已登录 Codex CLI。Agent 使用当前 Codex 账号和额度。

## Safety

默认使用 Codex `workspace-write` 沙箱和用户审批。当前版本没有自动绕过审批。请在执行前核对目标、路径和影响范围。

## Evaluation

![Benchmark](docs/assets/benchmark.svg)

详细数据见 [Benchmark](docs/BENCHMARK.md)，架构见 [Architecture](docs/ARCHITECTURE.md)，视频录制流程见 [Demo](demo/DEMO.md)。盲测是严格命令字符串匹配，不能把主题规模直接视为真实命中率。

## Release scope

公开版不包含用户学习数据库、终端历史、个人路径、API 凭据和旧版本备份。MIT License。
