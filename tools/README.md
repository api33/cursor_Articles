# 排版检查工具（仅 macOS，本机需装有 WPS）

| 文件 | 作用 |
|---|---|
| `check.sh [--db]` | 一步完成：用当前源文件生成临时 docx → WPS 转 PDF → 报告页数、留白较多的页、孤立在页底的标题。不覆盖成稿。 |
| `preview.sh in.docx out.pdf` | 把任意 docx 转成 PDF 预览 |
| `pdf2png.swift` | `pdf2png in.pdf 输出目录 [页号,从0起,逗号分隔] [缩放]`：把 PDF 页导出为 PNG |
| `sheet.swift` | `sheet in.pdf out.png 起始页 页数 每行列数 缩放`：多页拼成一张图，便于目检 |
| `fill.swift` | `fill in.pdf`：每页内容占版心的比例，用来找大块留白 |
| `orph.swift` | `orph in.pdf`：每页最后一行和第一行文字，用来找孤立在页底的标题 |
| `pdfall.swift` | `pdfall in.pdf`：导出全文文本 |
| `fonts.swift` | `fonts in.pdf 页数`：列出 PDF 里的字体和字号 |

Swift 工具首次运行 `check.sh` 时自动编译到 `tools/bin/`。WPS 命令行只能读 `~/Downloads` 下的文件，所以脚本必须在**关闭沙箱**的 Bash 中运行。
