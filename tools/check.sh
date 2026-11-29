#!/bin/bash
# check.sh [--db] : 用当前源文件生成一份临时 docx（不覆盖成稿），转 PDF 后报告页数、各页填充率和孤立在页底的标题
# 用法：在关闭沙箱的 Bash 中运行  tools/check.sh --db      输出在 tools/out/
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(dirname "$HERE")"; OUT="$HERE/out"; BIN="$HERE/bin"
mkdir -p "$OUT" "$BIN"
for t in pdf2png sheet fill orph pdfall fonts; do
  [ -x "$BIN/$t" ] || swiftc -O "$HERE/$t.swift" -o "$BIN/$t" 2>/dev/null
done
( cd "$ROOT/开题报告/src" && python3 build_docx.py "$OUT/check.docx" "$@" | grep -E "警告|参考文献" )
bash "$HERE/preview.sh" "$OUT/check.docx" "$OUT/check.pdf" >/dev/null
echo "页数：$("$BIN/fill" "$OUT/check.pdf" 2>/dev/null | wc -l | tr -d ' ')"
echo "填充率低于 90% 的页：$("$BIN/fill" "$OUT/check.pdf" 2>/dev/null | grep -vE ' (9[0-9]|100)%' | tr '\n' ' ')"
echo "页底为标题的页（应为空）："
"$BIN/orph" "$OUT/check.pdf" 2>/dev/null | grep -E "^[0-9]+ \| ([0-9]+(\.[0-9]+)+ |[0-9]+．)" | cut -c1-60 || true
