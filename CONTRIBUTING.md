# Contributing

欢迎提交中文问法、失败案例、测试数据和兼容性修复。

## 提交失败案例

请包含

- macOS 版本和芯片架构
- 中文原句
- 期望命令或结果
- 实际输出
- 是否实际执行
- 是否涉及个人路径或敏感信息

提交前请脱敏。不要上传终端历史、学习数据库、API 凭据、私有项目路径或截图中的私人内容。

## 本地检查

```zsh
python3 agent9_test.py
python3 tests9.py ~/.config/zsh/chinese-command.zsh
python3 verify9.py ~/.config/zsh/chinese-command.zsh
python3 validate82.py ~/.config/zsh/chinese-command.zsh
/bin/zsh -n v9.zsh
```

## Pull request 原则

每个 PR 只解决一个主题。新增能力需要一个回归问法和一个失败边界。不要把单个用户特例写成固定规则。
