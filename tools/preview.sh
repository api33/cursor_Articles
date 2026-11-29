#!/bin/bash
# preview.sh <in.docx> <out.pdf> : 用本机 WPS 命令行把 docx 转成 PDF（仅用于检查版式）
# 注意：WPS 只能读 ~/Downloads 下的文件，需在关闭沙箱的 Bash 中运行；WPS 命令行不认宋体、黑体等字体名，
#       所以先在预览副本里把字体名换成本机字体（正式稿不受影响），转出的 PDF 里字体显示不可信，只看版式和分页。
set -e
SRC="$1"; OUT="$2"; T="$HOME/Downloads/aitrack_render_tmp"; mkdir -p "$T"
N=prev_$(date +%s)_$RANDOM
python3 - "$SRC" "$T/$N.docx" <<'PY'
import sys,zipfile
src,dst=sys.argv[1],sys.argv[2]
zi=zipfile.ZipFile(src); zo=zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED)
m={'"宋体"':'"STSong"','"黑体"':'"Heiti SC"','"楷体"':'"Kaiti SC"','"华文行楷"':'"Xingkai SC"','"华文楷体"':'"STKaiti"'}
for it in zi.infolist():
    b=zi.read(it.filename)
    if it.filename.endswith('.xml'):
        s=b.decode('utf-8')
        for k,v in m.items(): s=s.replace(k,v)
        b=s.encode('utf-8')
    zo.writestr(it,b)
zo.close()
PY
/Applications/wpsoffice.app/Contents/MacOS/wpscli word2pdf "$T/$N.docx" -o "$T/$N.pdf" --timeout 180 2>&1 | grep -E "Done|Error"
cp "$T/$N.pdf" "$OUT"
rm -rf "$T"
