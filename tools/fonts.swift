import PDFKit
let doc = PDFDocument(url: URL(fileURLWithPath: CommandLine.arguments[1]))!
let maxp = Int(CommandLine.arguments[2]) ?? 3
for i in 0..<min(maxp, doc.pageCount) {
  print("=== page \(i+1)")
  guard let s = doc.page(at: i)?.attributedString else { continue }
  s.enumerateAttribute(.font, in: NSRange(location:0,length:s.length)) { v, r, _ in
    let f = v as? NSFont
    let t = s.attributedSubstring(from: r).string.replacingOccurrences(of:"\n", with:"⏎")
    print("\(f?.fontName ?? "?") \(f?.pointSize ?? 0) | \(t.prefix(40))")
  }
}
