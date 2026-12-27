import Foundation
import AVFoundation
import CoreGraphics
import CoreText
import ImageIO
import UniformTypeIdentifiers

let moviePath = CommandLine.arguments.count > 1 ? CommandLine.arguments[1] : "media/demo.mp4"
let posterPath = CommandLine.arguments.count > 2 ? CommandLine.arguments[2] : "media/demo-poster.png"
let gifPath = CommandLine.arguments.count > 3 ? CommandLine.arguments[3] : "media/demo.gif"
let width = 1280
let height = 720
let fps: Int32 = 30
let framesPerScene = Int(fps) * 5
let totalFrames = framesPerScene * 3

func color(_ r: CGFloat, _ g: CGFloat, _ b: CGFloat, _ a: CGFloat = 1) -> CGColor {
    CGColor(red: r, green: g, blue: b, alpha: a)
}

func drawText(_ ctx: CGContext, _ text: String, x: CGFloat, y: CGFloat, size: CGFloat, color: CGColor, bold: Bool = false) {
    let fontName = bold ? "PingFangSC-Semibold" : "PingFangSC-Regular"
    let font = CTFontCreateWithName(fontName as CFString, size, nil)
    let attrs: [NSAttributedString.Key: Any] = [
        NSAttributedString.Key(kCTFontAttributeName as String): font,
        NSAttributedString.Key(kCTForegroundColorAttributeName as String): color
    ]
    let line = CTLineCreateWithAttributedString(NSAttributedString(string: text, attributes: attrs))
    ctx.textPosition = CGPoint(x: x, y: y)
    CTLineDraw(line, ctx)
}

func drawTopText(_ ctx: CGContext, _ text: String, x: CGFloat, top: CGFloat, size: CGFloat, color: CGColor, bold: Bool = false) {
    drawText(ctx, text, x: x, y: CGFloat(height) - top - size, size: size, color: color, bold: bold)
}

func makeFrame(_ frame: Int) -> CVPixelBuffer {
    var buffer: CVPixelBuffer?
    CVPixelBufferCreate(kCFAllocatorDefault, width, height, kCVPixelFormatType_32ARGB, [
        kCVPixelBufferCGImageCompatibilityKey as String: true,
        kCVPixelBufferCGBitmapContextCompatibilityKey as String: true
    ] as CFDictionary, &buffer)
    let pb = buffer!
    CVPixelBufferLockBaseAddress(pb, [])
    defer { CVPixelBufferUnlockBaseAddress(pb, []) }
    let ctx = CGContext(data: CVPixelBufferGetBaseAddress(pb), width: width, height: height,
                        bitsPerComponent: 8, bytesPerRow: CVPixelBufferGetBytesPerRow(pb),
                        space: CGColorSpaceCreateDeviceRGB(),
                        bitmapInfo: CGImageAlphaInfo.premultipliedFirst.rawValue | CGBitmapInfo.byteOrder32Big.rawValue)!
    ctx.setFillColor(color(0.055, 0.075, 0.11)); ctx.fill(CGRect(x: 0, y: 0, width: width, height: height))
    ctx.setFillColor(color(0.10, 0.13, 0.19)); ctx.fill(CGRect(x: 0, y: CGFloat(height - 54), width: CGFloat(width), height: 54))
    for (x, c) in [(24.0, color(0.98, 0.38, 0.34)), (48.0, color(1.0, 0.75, 0.28)), (72.0, color(0.25, 0.82, 0.36))] {
        ctx.setFillColor(c); ctx.fillEllipse(in: CGRect(x: x, y: CGFloat(height - 32), width: 12, height: 12))
    }
    drawTopText(ctx, "zsh  ·  zh-terminal 演示", x: 500, top: 21, size: 17, color: color(0.72, 0.77, 0.85))

    let scenes: [[String]] = [
        ["$ 看一下当前 Git 分支", "git branch --show-current", "main"],
        ["$ 检查项目状态并运行测试", "Agent 读取环境", "1. git status --short", "2. python3 -m pytest", "测试通过 · 继续执行"],
        ["$ zh-skills", "本地经验", "成功执行 2 次 · 可复用", "下一次相近任务可以直接命中"]
    ]
    let scene = min(frame / framesPerScene, 2)
    let local = frame - scene * framesPerScene
    let visible = min(scenes[scene].count, max(1, local / 28 + 1))
    drawTopText(ctx, "~/demo/zh-terminal", x: 54, top: 100, size: 18, color: color(0.42, 0.78, 1.0), bold: true)
    for i in 0..<visible {
        let line = scenes[scene][i]
        let y = CGFloat(170 + i * 55)
        let isPrompt = line.hasPrefix("$")
        let lineColor = isPrompt ? color(0.95, 0.96, 0.98) : (scene == 2 && i == 1 ? color(1.0, 0.78, 0.28) : color(0.42, 0.92, 0.58))
        drawTopText(ctx, line, x: 70, top: y, size: isPrompt ? 27 : 25, color: lineColor, bold: isPrompt)
    }
    if visible == scenes[scene].count && (local / 15) % 2 == 0 {
        let lastY = CGFloat(170 + (visible - 1) * 55)
        let lastWidth: CGFloat = scene == 0 ? 52 : 26
        ctx.setFillColor(color(0.74, 0.83, 0.92)); ctx.fill(CGRect(x: 75 + lastWidth, y: CGFloat(height) - lastY - 27, width: 11, height: 30))
    }
    let labels = ["本机直接完成", "多步骤任务交给 Agent", "成功结果留在本机"]
    ctx.setFillColor(color(0.12, 0.16, 0.23)); ctx.fill(CGRect(x: 54, y: CGFloat(height - 668), width: 1172, height: 48))
    drawTopText(ctx, labels[scene], x: 75, top: 635, size: 19, color: color(0.70, 0.80, 0.94))
    drawTopText(ctx, "zh-terminal  ·  中文输入 / 本地命令 / Codex Agent", x: 720, top: 637, size: 16, color: color(0.47, 0.55, 0.67))
    return pb
}

func writePNG(_ buffer: CVPixelBuffer, to path: String) {
    CVPixelBufferLockBaseAddress(buffer, [])
    defer { CVPixelBufferUnlockBaseAddress(buffer, []) }
    let ctx = CGContext(data: CVPixelBufferGetBaseAddress(buffer), width: width, height: height,
                        bitsPerComponent: 8, bytesPerRow: CVPixelBufferGetBytesPerRow(buffer),
                        space: CGColorSpaceCreateDeviceRGB(),
                        bitmapInfo: CGImageAlphaInfo.premultipliedFirst.rawValue | CGBitmapInfo.byteOrder32Big.rawValue)!
    guard let image = ctx.makeImage(), let dest = CGImageDestinationCreateWithURL(URL(fileURLWithPath: path) as CFURL, UTType.png.identifier as CFString, 1, nil) else { return }
    CGImageDestinationAddImage(dest, image, nil); CGImageDestinationFinalize(dest)
}

func makeSmallImage(_ buffer: CVPixelBuffer) -> CGImage? {
    CVPixelBufferLockBaseAddress(buffer, [])
    defer { CVPixelBufferUnlockBaseAddress(buffer, []) }
    let ctx = CGContext(data: CVPixelBufferGetBaseAddress(buffer), width: width, height: height,
                        bitsPerComponent: 8, bytesPerRow: CVPixelBufferGetBytesPerRow(buffer),
                        space: CGColorSpaceCreateDeviceRGB(),
                        bitmapInfo: CGImageAlphaInfo.premultipliedFirst.rawValue | CGBitmapInfo.byteOrder32Big.rawValue)!
    guard let image = ctx.makeImage() else { return nil }
    let smallWidth = 640
    let smallHeight = 360
    guard let small = CGContext(data: nil, width: smallWidth, height: smallHeight,
                                bitsPerComponent: 8, bytesPerRow: smallWidth * 4,
                                space: CGColorSpaceCreateDeviceRGB(),
                                bitmapInfo: CGImageAlphaInfo.premultipliedFirst.rawValue | CGBitmapInfo.byteOrder32Big.rawValue) else { return nil }
    small.interpolationQuality = .high
    small.draw(image, in: CGRect(x: 0, y: 0, width: smallWidth, height: smallHeight))
    return small.makeImage()
}

func writeGIF(_ frames: [CGImage], to path: String) {
    guard !frames.isEmpty, let destination = CGImageDestinationCreateWithURL(URL(fileURLWithPath: path) as CFURL, UTType.gif.identifier as CFString, frames.count, nil) else { return }
    let properties: [CFString: Any] = [kCGImagePropertyGIFDictionary: [kCGImagePropertyGIFLoopCount: 0]]
    CGImageDestinationSetProperties(destination, properties as CFDictionary)
    let frameProperties: [CFString: Any] = [kCGImagePropertyGIFDictionary: [kCGImagePropertyGIFDelayTime: 1.0 / 6.0]]
    for frame in frames { CGImageDestinationAddImage(destination, frame, frameProperties as CFDictionary) }
    CGImageDestinationFinalize(destination)
}

let outputURL = URL(fileURLWithPath: moviePath)
try? FileManager.default.removeItem(at: outputURL)
let writer = try AVAssetWriter(outputURL: outputURL, fileType: .mp4)
let input = AVAssetWriterInput(mediaType: .video, outputSettings: [
    AVVideoCodecKey: AVVideoCodecType.h264,
    AVVideoWidthKey: width,
    AVVideoHeightKey: height,
    AVVideoCompressionPropertiesKey: [AVVideoAverageBitRateKey: 2_800_000]
])
input.expectsMediaDataInRealTime = false
let adaptor = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: input, sourcePixelBufferAttributes: [
    kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32ARGB,
    kCVPixelBufferWidthKey as String: width,
    kCVPixelBufferHeightKey as String: height
])
var gifFrames: [CGImage] = []
writer.add(input)
writer.startWriting(); writer.startSession(atSourceTime: .zero)
for i in 0..<totalFrames {
    while !input.isReadyForMoreMediaData { Thread.sleep(forTimeInterval: 0.002) }
    let frame = makeFrame(i)
    if i == 0 { writePNG(frame, to: posterPath) }
    if i % 10 == 0, let image = makeSmallImage(frame) { gifFrames.append(image) }
    adaptor.append(frame, withPresentationTime: CMTime(value: CMTimeValue(i), timescale: fps))
}
input.markAsFinished()
let group = DispatchGroup(); group.enter()
writer.finishWriting { group.leave() }
group.wait()
try? FileManager.default.removeItem(at: URL(fileURLWithPath: gifPath))
writeGIF(gifFrames, to: gifPath)
print("wrote \(moviePath)")
