import PDFKit
import AppKit
let doc = PDFDocument(url: URL(fileURLWithPath: CommandLine.arguments[1]))!
let scale: CGFloat = 0.5
for i in 0..<doc.pageCount {
    let page = doc.page(at: i)!
    let b = page.bounds(for: .mediaBox)
    let w = Int(b.width * scale), h = Int(b.height * scale)
    let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: w, pixelsHigh: h, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
    let ctx = NSGraphicsContext(bitmapImageRep: rep)!
    ctx.cgContext.setFillColor(NSColor.white.cgColor); ctx.cgContext.fill(CGRect(x: 0, y: 0, width: w, height: h))
    ctx.cgContext.scaleBy(x: scale, y: scale); page.draw(with: .mediaBox, to: ctx.cgContext)
    let footer = Int(Double(h) * 0.90)
    var last = 0
    for y in 0..<footer {
        var dark = 0
        for x in Int(Double(w)*0.15)..<Int(Double(w)*0.85) { if rep.colorAt(x: x, y: y)!.brightnessComponent < 0.6 { dark += 1 } }
        if dark > 2 && dark < Int(Double(w)*0.6) { last = y }
    }
    print(i + 1, String(format: "%.0f%%", Double(last) / Double(footer) * 100))
}
