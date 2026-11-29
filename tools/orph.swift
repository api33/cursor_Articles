import PDFKit
// 列出每页最后一行正文（页码之前），用于发现孤立在页底的标题或图
let doc = PDFDocument(url: URL(fileURLWithPath: CommandLine.arguments[1]))!
for i in 0..<doc.pageCount {
  let lines = (doc.page(at: i)!.string ?? "").split(separator: "\n").map(String.init).filter { !$0.trimmingCharacters(in: .whitespaces).isEmpty }
  if lines.count >= 2 { print(i + 1, "|", lines[lines.count - 2].prefix(40), "||", lines[0].prefix(30)) }
}
