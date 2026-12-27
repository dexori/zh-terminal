# Launch guide

## 核心定位

公开传播时只强调一个主张：**中文终端入口保留本地速度，陌生任务交给成熟 Agent，真实执行结果可以沉淀为本地经验。**

不要把主题数量当作命中率，也不要宣传“完全自动化”。最可信的材料是可复现的终端录屏、盲测原始数据和安全边界。

## 首发材料

1. GitHub README 首屏展示 30 秒体验
2. 60 秒终端演示视频
3. 架构图和基准图表
4. `data/blind9.tsv`、`data/checks.tsv` 等原始数据
5. 一个本地任务和一个 Agent 多步骤任务
6. 明确写出当前限制和审批行为

## 60 秒视频结构

| 时间 | 画面 | 目标 |
|---|---|---|
| 0–8 秒 | 输入中文查看 Git 当前分支 | 展示本地快速路径 |
| 8–18 秒 | Tab 预览并回车 | 展示终端交互 |
| 18–42 秒 | 输入“检查项目状态并运行测试” | 展示 Codex Agent 进度 |
| 42–52 秒 | 显示工具调用、验证和结果 | 展示闭环 |
| 52–60 秒 | `zh-agent-stop` 和 `zh-skills` | 展示可控与可学习 |

## 推荐发布渠道

### 国际开发者渠道

- GitHub Release 和 Discussions
- Hacker News，标题要聚焦问题和可复现结果
- Reddit `r/commandline`、`r/macOS`、`r/LocalLLaMA`
- X / Bluesky，发布 30–60 秒短视频和一张架构图

### 中文开发者渠道

- V2EX 的程序员、macOS 和 AI 相关节点
- 知乎的终端、AI Agent、macOS 自动化话题
- 小红书或 B 站，用短视频展示真实终端过程
- 个人公众号或博客，发布完整测试数据和设计取舍

每个平台只发布一次原生内容。不要复制粘贴相同广告，也不要用机器人刷评论。

## 标题建议

中文标题

> 我做了一个中文优先的 macOS 终端助手：本地快速匹配，陌生任务交给 Codex Agent

英文标题

> zh-terminal: a Chinese-first macOS terminal that keeps local fast paths and hands unknown tasks to a native agent

## 关键指标

首发后只看这些指标

- README 到安装命令的点击率
- 安装成功率
- 首次运行到首次成功任务的时间
- GitHub Star、Fork、Issue 和复现案例
- 盲测新增问法的覆盖率和精确率
- Agent 任务的取消率和失败恢复率

## 四周节奏

- 第 1 周，发布 v1.0.0，收集安装和兼容性问题
- 第 2 周，补充 20 个真实失败案例和回归测试
- 第 3 周，发布演示视频和一次基准复测
- 第 4 周，根据用户反馈发布 v1.1，优先修复高频阻塞问题
