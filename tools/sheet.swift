import PDFKit
import AppKit
let a = CommandLine.arguments
let doc = PDFDocument(url: URL(fileURLWithPath: a[1]))!
let first = Int(a[3])!, count = Int(a[4])!, cols = Int(a[5])!, scale = CGFloat(Double(a[6])!)
let b0 = doc.page(at: 0)!.bounds(for: .mediaBox)
let pw = Int(b0.width * scale), ph = Int(b0.height * scale)
let n = min(count, doc.pageCount - first)
let rows = (n + cols - 1) / cols
let W = cols * (pw + 6), H = rows * (ph + 6)
let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: W, pixelsHigh: H, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
let cg = NSGraphicsContext(bitmapImageRep: rep)!.cgContext
cg.setFillColor(NSColor.gray.cgColor); cg.fill(CGRect(x: 0, y: 0, width: W, height: H))
for k in 0..<n {
    let page = doc.page(at: first + k)!
    let r = k / cols, c = k % cols
    let x = CGFloat(c * (pw + 6) + 3), y = CGFloat(H - (r + 1) * (ph + 6) + 3)
    cg.saveGState()
    cg.setFillColor(NSColor.white.cgColor); cg.fill(CGRect(x: x, y: y, width: CGFloat(pw), height: CGFloat(ph)))
    cg.translateBy(x: x, y: y); cg.scaleBy(x: scale, y: scale)
    page.draw(with: .mediaBox, to: cg)
    cg.restoreGState()
}
try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: a[2]))
