# Architecture

```mermaid
flowchart LR
  A[中文输入] --> B{本地是否确定}
  B -- 是 --> C[本地规则 / 主题 / 个人经验]
  B -- 否 --> D[Codex 原生 Agent]
  D --> E[检查、执行、验证、修复]
  E --> F[确认与停止机制]
  E --> G[(SQLite 学习库)]
  G --> C
```

V1.0 的重点是把本地快速路径和 Codex 原生 Agent 组合起来。未知任务统一交给 Agent，避免维护两套云端单步协议。
