# Demo video

`demo.mp4` 是一段 15 秒的终端演示，依次展示本地命令、多步骤 Agent 任务和本地经验。画面使用演示目录，没有用户路径、历史记录或凭据。`demo.gif` 用于在 GitHub README 里直接预览。

封面图是 `demo-poster.png`。视频由 `make_demo.swift` 生成，修改字幕后可以重新导出。

```zsh
swiftc make_demo.swift -o /tmp/make_zh_demo \\
  -framework AVFoundation -framework CoreGraphics -framework CoreText \\
  -framework ImageIO -framework UniformTypeIdentifiers
/tmp/make_zh_demo demo.mp4 demo-poster.png demo.gif
```
