import AppKit
let a = CommandLine.arguments
let scale = Double(a.count > 3 ? a[3] : "2")!
guard let img = NSImage(contentsOfFile: a[1]) else { print("load fail"); exit(1) }
let w = Int(img.size.width * scale), h = Int(img.size.height * scale)
let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: w, pixelsHigh: h, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
NSGraphicsContext.saveGraphicsState()
NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
NSColor.white.setFill(); NSRect(x:0,y:0,width:w,height:h).fill()
img.draw(in: NSRect(x:0,y:0,width:w,height:h))
NSGraphicsContext.restoreGraphicsState()
let data = rep.representation(using: .png, properties: [:])!
try! data.write(to: URL(fileURLWithPath: a[2]))
print("ok \(w)x\(h)")
