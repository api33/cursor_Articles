# -*- coding: utf-8 -*-
"""build_docx.py —— 由 content_*.md + references.py + figures/ 生成开题报告 .docx（仅依赖标准库）

用法： python3 build_docx.py <输出.docx>
标记语法（content_*.md）：
  # / ## / ###        一级（报告大项）/ 二级 / 三级标题
  !prompt 文本        样表中的填写提示（灰底框）
  !fig key|文件|图题|宽度cm
  !table key|表题|列宽cm,...   随后若干行 “a | b | c”，首行为表头，以 !end 结束
  !eq 公式|编号       !code ... !end      !references      !pagebreak
  行内：**粗体**  _{下标}  ^{上标}  [@key,@key2] 引用  {fig:key} {tab:key} 交叉引用
"""
import datetime
import os
import re
import struct
import sys
import zipfile
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
FIG_DIR = os.path.join(HERE, "..", "figures")
sys.path.insert(0, HERE)
from references import REFS  # noqa: E402

TEXT_W_CM = 14.6          # A4 宽 21 cm − 左右页边距 3.17 cm×2
TEXT_W_TW = 8278          # 14.6 cm 对应 twip
BOX_MAR_TW = 108          # 方框左右内边距（0.19 cm），与范例表格一致
INNER_TW = TEXT_W_TW - 2 * BOX_MAR_TW   # 方框内可用宽度
INNER_CM = INNER_TW / 567.0
CM_TW = 567.0
CM_EMU = 360000

TITLE_CN = "基于端到端智能跟踪基础模型的目标跟踪系统设计与实现"
TITLE_EN = "Design and Implementation of a Target Tracking System Based on End-to-End Intelligent Tracking Foundation Models"
ABSTRACT = [
    "雷达目标跟踪系统是空情监视、防空预警等系统的核心软件，负责把雷达送来的点迹实时处理为连续稳定的目标航迹。传统跟踪系统的点迹关联和"
    "状态滤波主要依赖全局最近邻和卡尔曼滤波等经典算法，在目标机动、航迹交叉和杂波较强时性能下降，且需要大量人工调参。近年来，基于深度学习的"
    "跟踪模型在关联和滤波上都表现出优于传统方法的效果，但这些模型大多停留在离线验证阶段，缺少能在实时系统中可靠运行的工程载体。"
    "本文以人工智能（AI）点迹关联模型和基于 Transformer 编码器的滤波模型为核心，设计并实现一套目标跟踪系统，使智能模型能够在真实的雷达数据"
    "链路中稳定运行。",
    "系统设计的关键问题是把智能模型可靠地组织到跟踪处理流程中，包括雷达数据的实时接入、AI 模型与传统算法的协同、AI 输出异常时的降级处理"
    "以及与现有跟踪软件的集成。本文采用面向对象的分析与设计方法，用统一建模语言进行需求建模和概要设计，按增量迭代的方式开发。系统整体架构主要包含"
    "五个子系统：数据接入与录取回放、跟踪处理、智能推理服务、航迹输出与分发以及显控调试与评测。其中跟踪处理子系统是整个系统的核心，负责点迹"
    "关联、状态滤波和航迹管理，关联和滤波均可在传统算法和 AI 模型之间切换；数据接入子系统参照国际通用的 ASTERIX 监视数据交换标准接收点迹报文"
    "并按天线扫描组帧，支持原始数据的录取与回放；智能推理服务子系统负责模型加载、批量推理和异常降级；航迹输出子系统以报文形式向显控终端发送"
    "航迹，并以插件形式嵌入现有跟踪软件；显控调试与评测子系统提供态势显示、参数在线调整和策略对比评测等功能。",
    "本课题预期完成一套既可独立部署、也可以插件形式嵌入其他跟踪软件的目标跟踪系统软件，形成需求分析、概要设计、详细设计和测试等技术文档，"
    "并完成学位论文。系统的特色在于采用“智能模型 + 传统算法”双通道和运行时降级机制保证 AI 环节可靠运行，数据接口与真实雷达系统一致并支持"
    "原始报文的录取回放，显控与处理分离、参数和策略可在线调整，从而为智能跟踪模型在真实数据上的验证和逐步上线提供工程载体。",
]
ABSTRACT_DB = list(ABSTRACT)
ABSTRACT_DB[1] = ABSTRACT_DB[1].replace("显控调试与评测子系统提供态势显示、参数在线调整和策略对比评测等功能。",
                                        "显控调试与评测子系统提供态势显示、参数调整和策略评测等功能，并用 SQLite 数据库管理历史航迹和评测结果。")
ABSTRACT_DB[1] = ABSTRACT_DB[1].replace("本文采用面向对象的分析与设计方法，用统一建模语言进行需求建模和概要设计，按增量迭代的方式开发。",
                                        "本文采用面向对象方法，用统一建模语言建模，按增量迭代方式开发。")
ABSTRACT_DB[1] = ABSTRACT_DB[1].replace("其中跟踪处理子系统是整个系统的核心，负责", "其中跟踪处理子系统是核心，负责")
assert ABSTRACT_DB[1] != ABSTRACT[1]
KEYWORDS_CN = "目标跟踪系统  智能跟踪模型  点迹关联  数据录取回放  插件化架构"
KEYWORDS_EN = "Target tracking system / Intelligent tracking model / Plot-track association / " \
              "Data recording and replay / Plug-in architecture"
SOURCE = "自选课题：以 AI 点迹关联与 AI 滤波模型为核心的目标跟踪系统设计与实现。"


# ============================================================ 解析
def parse(files):
    blocks = []
    for fn in files:
        lines = open(os.path.join(HERE, fn), encoding="utf-8").read().split("\n")
        i = 0
        while i < len(lines):
            ln = lines[i].rstrip()
            i += 1
            if not ln.strip():
                continue
            if ln.startswith("#### "):
                blocks.append(("h4", ln[5:].strip()))
            elif ln.startswith("### "):
                blocks.append(("h3", ln[4:].strip()))
            elif ln.startswith("## "):
                blocks.append(("h2", ln[3:].strip()))
            elif ln.startswith("# "):
                blocks.append(("h1", ln[2:].strip()))
            elif ln.startswith("!prompt "):
                blocks.append(("prompt", ln[8:].strip()))
            elif ln.startswith("!fig "):
                parts = [x.strip() for x in ln[5:].split("|")]
                if len(parts) == 3:  # 省略文件名：按 figNN_<key>.png 查找
                    import glob
                    hit = glob.glob(os.path.join(FIG_DIR, f"fig??_{parts[0]}.png"))
                    if len(hit) != 1:
                        raise FileNotFoundError(f"找不到图 {parts[0]}")
                    parts = [parts[0], os.path.basename(hit[0]), parts[1], parts[2]]
                key, f, cap, w = parts
                blocks.append(("fig", key, f, cap, float(w)))
            elif ln.startswith("!table "):
                key, cap, ws = [x.strip() for x in ln[7:].split("|")]
                rows = []
                while not lines[i].startswith("!end"):
                    if lines[i].strip():
                        rows.append([c.strip() for c in lines[i].split(" | ")])
                    i += 1
                i += 1
                blocks.append(("table", key, cap, [float(x) for x in ws.split(",")], rows))
            elif ln.startswith("!eq "):
                eq, num = ln[4:].rsplit("|", 1)
                blocks.append(("eq", eq.strip(), num.strip()))
            elif ln.startswith("!code"):
                code = []
                while not lines[i].startswith("!end"):
                    code.append(lines[i])
                    i += 1
                i += 1
                blocks.append(("code", code))
            elif ln.startswith("!references"):
                blocks.append(("refs",))
            elif ln.startswith("!pagebreak"):
                blocks.append(("pagebreak",))
            else:
                blocks.append(("p", ln.strip()))
    return blocks


CITE_RE = re.compile(r"\[@([^\]]+)\]")


def number_everything(blocks):
    figs, tabs, cites = {}, {}, []
    def scan(text):
        for m in CITE_RE.finditer(text):
            for k in m.group(1).split(","):
                k = k.strip().lstrip("@")
                if k not in REFS:
                    raise KeyError(f"未知文献键: {k}")
                if k not in cites:
                    cites.append(k)
    # 图表按“部分”分别编号：二→2，三→3 ……，形如 图3-1、表3-1
    cn = "一二三四五六七八九"
    ch, nf, nt = 0, 0, 0
    mentioned = ""
    for b in blocks:
        if b[0] == "h1" and b[1][:1] in cn:
            ch, nf, nt = cn.index(b[1][:1]) + 1, 0, 0
        if b[0] == "fig":
            nf += 1
            figs[b[1]] = f"{ch}-{nf}"
            if "{fig:%s}" % b[1] not in mentioned:
                print(f"警告：图 {b[1]} 出现在首次提及之前")
        elif b[0] == "table":
            nt += 1
            tabs[b[1]] = f"{ch}-{nt}"
            if "{tab:%s}" % b[1] not in mentioned:
                print(f"警告：表 {b[1]} 出现在首次提及之前")
            mentioned += " ".join(" ".join(r) for r in b[4])
        elif b[0] in ("p", "h1", "h2", "h3", "h4"):
            mentioned += b[1]
    for b in blocks:
        if b[0] in ("p", "h1", "h2", "h3", "h4"):
            scan(b[1])
        elif b[0] == "table":
            for r in b[4]:
                for c in r:
                    scan(c)
    return figs, tabs, cites


def compress(nums):
    nums = sorted(set(nums))
    out, i = [], 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
            j += 1
        out.append(f"{nums[i]}-{nums[j]}" if j - i >= 2 else ",".join(str(n) for n in nums[i:j + 1]))
        i = j + 1
    return ",".join(out)


# ============================================================ 行内 → runs
def rpr(font_cn="宋体", font_en="Times New Roman", size=24, bold=False, italic=False, color=None, vert=None):
    s = f'<w:rFonts w:ascii="{font_en}" w:hAnsi="{font_en}" w:eastAsia="{font_cn}" w:cs="{font_en}"/>'
    if bold:
        s += "<w:b/><w:bCs/>"
    if italic:
        s += "<w:i/><w:iCs/>"
    if color:
        s += f'<w:color w:val="{color}"/>'
    s += f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>'
    if vert:
        s += f'<w:vertAlign w:val="{vert}"/>'
    return f"<w:rPr>{s}</w:rPr>"


def run(text, **kw):
    t = escape(text)
    return f'<w:r>{rpr(**kw)}<w:t xml:space="preserve">{t}</w:t></w:r>'


class Ctx:
    figs = {}
    tabs = {}
    cites = []


def inline(text, size=24, font_cn="宋体", font_en="Times New Roman", bold=False, color=None, italic=False):
    text = re.sub(r"\{fig:(\w+)\}", lambda m: f"图{Ctx.figs[m.group(1)]}", text)
    text = re.sub(r"\{tab:(\w+)\}", lambda m: f"表{Ctx.tabs[m.group(1)]}", text)
    text = CITE_RE.sub(lambda m: "\x01" + compress([Ctx.cites.index(k.strip().lstrip("@")) + 1
                                                     for k in m.group(1).split(",")]) + "\x02", text)
    out = []
    pat = re.compile(r"(\*\*.+?\*\*|_\{[^}]*\}|\^\{[^}]*\}|\x01[^\x02]*\x02)")
    for part in pat.split(text):
        if not part:
            continue
        base = dict(size=size, font_cn=font_cn, font_en=font_en, bold=bold, color=color, italic=italic)
        if part.startswith("**") and part.endswith("**"):
            base["bold"] = True
            base["font_cn"] = "黑体" if font_cn == "宋体" else font_cn
            out.append(run(part[2:-2], **base))
        elif part.startswith("_{"):
            out.append(run(part[2:-1], **{**base, "vert": "subscript"}))
        elif part.startswith("^{"):
            out.append(run(part[2:-1], **{**base, "vert": "superscript"}))
        elif part.startswith("\x01"):
            out.append(run("[" + part[1:-1] + "]", **{**base, "vert": "superscript"}))
        else:
            out.append(run(part, **base))
    return "".join(out)


def para(runs, style=None, jc=None, ind_first=None, spacing=None, keep_next=False, extra=""):
    # CT_PPr 元素顺序：pStyle, keepNext, tabs, spacing, ind, jc
    p = ""
    if style:
        p += f'<w:pStyle w:val="{style}"/>'
    if keep_next:
        p += "<w:keepNext/>"
    p += extra
    if spacing:
        p += spacing
    if ind_first is not None:
        p += ind_first
    if jc:
        p += f'<w:jc w:val="{jc}"/>'
    return f"<w:p><w:pPr>{p}</w:pPr>{runs}</w:p>"


NO_INDENT = '<w:ind w:firstLine="0" w:firstLineChars="0"/>'


# ============================================================ 图、表、公式
class Media:
    items = []


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    w, h = struct.unpack(">II", head[16:24])
    return w, h


def figure(key, fname, caption, width_cm):
    path = os.path.join(FIG_DIR, fname)
    w, h = png_size(path)
    wcm = min(width_cm, INNER_CM)
    hcm = wcm * h / w
    if hcm > 20.0:  # 防止超高
        wcm, hcm = wcm * 20.0 / hcm, 20.0
    Media.items.append((fname, path))
    rid = f"rIdImg{len(Media.items)}"
    n = len(Media.items)
    cx, cy = int(wcm * CM_EMU), int(hcm * CM_EMU)
    drawing = (f'<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/>'
               f'<wp:docPr id="{n}" name="图片 {n}"/><wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/>'
               f'</wp:cNvGraphicFramePr><a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
               f'<pic:pic><pic:nvPicPr><pic:cNvPr id="{n}" name="{fname}"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill>'
               f'<a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm>'
               f'<a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
               f'</pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>')
    xml = para(drawing, jc="center", ind_first=NO_INDENT, keep_next=True,
               spacing='<w:spacing w:before="120" w:after="0" w:line="240" w:lineRule="auto"/>')
    xml += para(run(f"图{Ctx.figs[key]}  ", font_cn="黑体", size=21) + inline(caption, size=21), style="Caption",
                jc="center", ind_first=NO_INDENT)
    Estimate.add_fig(hcm)
    return xml


def cell(content_xml, width_tw, shade=None, span=1, vmerge=None, valign="center"):
    pr = f'<w:tcW w:w="{int(width_tw)}" w:type="dxa"/>'
    if span > 1:
        pr += f'<w:gridSpan w:val="{span}"/>'
    if vmerge == "restart":
        pr += '<w:vMerge w:val="restart"/>'
    elif vmerge == "continue":
        pr += "<w:vMerge/>"
    if shade:
        pr += f'<w:shd w:val="clear" w:color="auto" w:fill="{shade}"/>'
    pr += f'<w:vAlign w:val="{valign}"/>'
    return f"<w:tc><w:tcPr>{pr}</w:tcPr>{content_xml}</w:tc>"


def tbl(rows_xml, widths_tw, borders=True, header_repeat=True):
    b = ('<w:tblBorders><w:top w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
         '<w:left w:val="single" w:sz="4" w:space="0" w:color="000000"/><w:bottom w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
         '<w:right w:val="single" w:sz="4" w:space="0" w:color="000000"/><w:insideH w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
         '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="000000"/></w:tblBorders>') if borders else \
        '<w:tblBorders><w:top w:val="nil"/><w:left w:val="nil"/><w:bottom w:val="nil"/><w:right w:val="nil"/>' \
        '<w:insideH w:val="nil"/><w:insideV w:val="nil"/></w:tblBorders>'
    total = int(sum(widths_tw))
    pr = (f'<w:tblW w:w="{total}" w:type="dxa"/><w:jc w:val="center"/>{b}<w:tblLayout w:type="fixed"/>'
          '<w:tblCellMar><w:top w:w="28" w:type="dxa"/><w:left w:w="85" w:type="dxa"/><w:bottom w:w="28" w:type="dxa"/>'
          '<w:right w:w="85" w:type="dxa"/></w:tblCellMar>')
    grid = "".join(f'<w:gridCol w:w="{int(w)}"/>' for w in widths_tw)
    return f"<w:tbl><w:tblPr>{pr}</w:tblPr><w:tblGrid>{grid}</w:tblGrid>{rows_xml}</w:tbl>"


def tpara(text, bold=False, jc="left", size=21):
    return para(inline(text, size=size, bold=bold, font_cn="宋体"), style="TableText", jc=jc,
                ind_first=NO_INDENT)


def table(key, caption, widths_cm, rows):
    scale = INNER_CM / sum(widths_cm)
    widths = [w * scale * CM_TW for w in widths_cm]
    widths[-1] += INNER_TW - sum(widths)
    xml = para(run(f"表{Ctx.tabs[key]}  ", font_cn="黑体", size=21) + inline(caption, size=21), style="Caption",
               jc="center", ind_first=NO_INDENT, keep_next=True,
               spacing='<w:spacing w:before="120" w:after="60" w:line="240" w:lineRule="auto"/>')
    body = ""
    for ri, r in enumerate(rows):
        if len(r) != len(widths):
            raise ValueError(f"表 {key} 第 {ri} 行列数 {len(r)} ≠ {len(widths)}: {r}")
        trpr = "<w:trPr><w:cantSplit/>" + ("<w:tblHeader/>" if ri == 0 else "") + "</w:trPr>"
        cells = ""
        for ci, c in enumerate(r):
            short = len(re.sub(r"\[@[^\]]+\]", "", c)) <= 8
            cells += cell(tpara(c, bold=(ri == 0), jc="center" if (ri == 0 or short) else "left"), widths[ci],
                          shade=None)
        body += f"<w:tr>{trpr}{cells}</w:tr>"
        Estimate.add_row(r, widths)
    xml += tbl(body, widths)
    xml += para("", ind_first=NO_INDENT, spacing='<w:spacing w:before="0" w:after="0" w:line="200" w:lineRule="exact"/>')
    return xml


def equation(eq, num):
    tabs = f'<w:tabs><w:tab w:val="center" w:pos="{INNER_TW // 2}"/><w:tab w:val="right" w:pos="{INNER_TW}"/></w:tabs>'
    runs = "<w:r><w:tab/></w:r>" + inline(eq, size=24) + "<w:r><w:tab/></w:r>" + run(num, size=24)
    Estimate.lines += 1.3
    return para(runs, ind_first=NO_INDENT, extra=tabs,
                spacing='<w:spacing w:before="60" w:after="60" w:line="360" w:lineRule="auto"/>')


def code_block(lines):
    ps = ""
    for ln in lines:
        ps += para(run(ln if ln else " ", font_cn="宋体", font_en="Consolas", size=18), style="Code", ind_first=NO_INDENT)
    Estimate.lines += len(lines) * 0.68 + 0.8
    return tbl(f"<w:tr>{cell(ps, TEXT_W_TW, shade='F4F6F8')}</w:tr>", [TEXT_W_TW]) + \
        para("", ind_first=NO_INDENT, spacing='<w:spacing w:before="0" w:after="0" w:line="120" w:lineRule="exact"/>')


def prompt_box(text):
    """表格中的填写提示：方框内第一段，宋体加粗（与范例一致）"""
    Estimate.lines += 2
    return para(run(text, font_cn="宋体", size=24, bold=True), jc="both", ind_first=NO_INDENT,
                spacing='<w:spacing w:before="60" w:after="60" w:line="360" w:lineRule="auto"/>')


def box(content_xml, min_h_tw=None):
    """范例式方框：单行单列、四边实线的表格，内容可跨页（行允许跨页断开）"""
    if not content_xml.rstrip().endswith("</w:p>"):
        content_xml += para("", ind_first=NO_INDENT)
    bd = ''.join(f'<w:{e} w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
                 for e in ("top", "left", "bottom", "right"))
    pr = (f'<w:tblW w:w="{TEXT_W_TW}" w:type="dxa"/><w:jc w:val="center"/><w:tblBorders>{bd}</w:tblBorders>'
          '<w:tblLayout w:type="fixed"/><w:tblCellMar><w:top w:w="57" w:type="dxa"/>'
          f'<w:left w:w="{BOX_MAR_TW}" w:type="dxa"/><w:bottom w:w="57" w:type="dxa"/>'
          f'<w:right w:w="{BOX_MAR_TW}" w:type="dxa"/></w:tblCellMar>')
    trpr = f'<w:trPr><w:trHeight w:val="{min_h_tw}" w:hRule="atLeast"/></w:trPr>' if min_h_tw else ""
    return (f'<w:tbl><w:tblPr>{pr}</w:tblPr><w:tblGrid><w:gridCol w:w="{TEXT_W_TW}"/></w:tblGrid>'
            f'<w:tr>{trpr}<w:tc><w:tcPr><w:tcW w:w="{TEXT_W_TW}" w:type="dxa"/></w:tcPr>{content_xml}</w:tc></w:tr></w:tbl>')


def references():
    xml = ""
    for i, k in enumerate(Ctx.cites, 1):
        xml += para(run(f"[{i}] ", size=21) + run(REFS[k], size=21), style="RefItem")
        Estimate.lines += max(1, len(REFS[k]) / 70.0) * 0.85
    return xml


# ============================================================ 页数估算
class Estimate:
    lines = 0.0           # 以正文行（小四、1.5 倍行距，约 23.4 pt）计
    fig_cm = 0.0

    @classmethod
    def add_text(cls, text, chars_per_line=34.0, factor=1.0):
        n = len(re.sub(r"\*\*|\[@[^\]]+\]|_\{|\^\{|\}", "", text))
        cls.lines += max(1, -(-n // chars_per_line)) * factor

    @classmethod
    def add_fig(cls, hcm):
        cls.fig_cm += hcm + 1.4

    @classmethod
    def add_row(cls, r, widths):
        mx = 1
        for c, w in zip(r, widths):
            cpl = max(3, (w / CM_TW - 0.3) / 0.37)
            mx = max(mx, -(-len(c) // int(cpl)))
        cls.lines += (mx * 14.2 + 3) / 23.4

    @classmethod
    def pages(cls):
        text_pt = cls.lines * 23.4 + cls.fig_cm * 28.35
        return text_pt / 698.0


# ============================================================ 封面、说明、简况
def cover():
    xml = ""
    for _ in range(2):
        xml += para("", ind_first=NO_INDENT)
    xml += para(run("中国科学技术大学", font_cn="华文行楷", size=56), jc="center", ind_first=NO_INDENT,
                spacing='<w:spacing w:before="0" w:after="200"/>')
    xml += para(run("专业学位研究生学位申请成果", font_cn="黑体", size=44, bold=True), jc="center",
                ind_first=NO_INDENT, spacing='<w:spacing w:before="0" w:after="120"/>')
    xml += para(run("开题报告", font_cn="黑体", size=44, bold=True), jc="center",
                ind_first=NO_INDENT, spacing='<w:spacing w:before="0" w:after="700"/>')
    rows = [("学位申请成果题目", TITLE_CN), ("学生姓名", "（待填）"), ("学生学号", "（待填）"), ("校内导师", "（待填）"),
            ("第二导师", "（选填）"), ("实践导师", "（待填）"), ("所在院系", "软件学院"), ("专业类别", "电子信息 0854"),
            ("专业领域", "软件工程 085405"), ("填表日期", "（待填）")]
    w1, w2 = 3000, 4700
    body = ""
    for k, v in rows:
        lab = para(run(k + "：", font_cn="宋体", size=30, bold=True), jc="distribute", ind_first=NO_INDENT,
                   spacing='<w:spacing w:before="80" w:after="80" w:line="300" w:lineRule="auto"/>')
        val = para(run(v, font_cn="宋体", size=30 if len(v) < 20 else 24, bold=len(v) < 20), jc="center", ind_first=NO_INDENT,
                   spacing='<w:spacing w:before="80" w:after="80" w:line="300" w:lineRule="auto"/>')
        c1 = cell(lab, w1, valign="bottom")
        c2 = (f'<w:tc><w:tcPr><w:tcW w:w="{w2}" w:type="dxa"/><w:tcBorders><w:bottom w:val="single" w:sz="6" '
              f'w:space="0" w:color="000000"/></w:tcBorders><w:vAlign w:val="bottom"/></w:tcPr>{val}</w:tc>')
        body += f"<w:tr>{c1}{c2}</w:tr>"
    xml += tbl(body, [w1, w2], borders=False)
    for _ in range(3):
        xml += para("", ind_first=NO_INDENT)
    xml += para(run("中国科学技术大学研究生院培养处", font_cn="宋体", size=30, bold=True), jc="center", ind_first=NO_INDENT)
    xml += para(run("二零二五年三月  制表", font_cn="宋体", size=30, bold=True), jc="center", ind_first=NO_INDENT)
    xml += para('<w:r><w:br w:type="page"/></w:r>', ind_first=NO_INDENT)
    # 说明页
    xml += para(run("说    明", font_cn="黑体", size=36, bold=True), jc="center", ind_first=NO_INDENT,
                spacing='<w:spacing w:before="600" w:after="600"/>')
    notes = ["学位申请成果的开题报告是保证研究生培养质量的一个重要环节，为了加强对研究生培养的过程管理，规范其学位申请成果的开题报告，特制此表。",
             "学位申请成果开题报告，应该在学位授予点或培养单位组织的学术报告会上报告，听取意见，论证后再填写此表。",
             "此表经导师签字后，交培养单位研究生教学管理办公室存档。",
             "研究生在提交学位申请时，必须提交该学位申请成果开题报告。"]
    for i, n in enumerate(notes, 1):
        xml += para(run(f"{i}．{n}", size=28), spacing='<w:spacing w:before="0" w:after="200" w:line="440" w:lineRule="auto"/>')
    return xml


def section_break_cover():
    return ('<w:p><w:pPr><w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1440" w:right="1800" '
            'w:bottom="1440" w:left="1800" w:header="851" w:footer="992" w:gutter="0"/><w:cols w:space="425"/>'
            '</w:sectPr></w:pPr></w:p>')


def summary_table():
    W = [1050, 1280, 2070, 1300, 2578]
    W[-1] += TEXT_W_TW - sum(W)
    def lab(t):
        return para(run(t, font_cn="宋体", size=21, bold=True), style="TableText", jc="center", ind_first=NO_INDENT)
    def val(t, jc="left"):
        return para(run(t, size=21), style="TableText", jc=jc, ind_first=NO_INDENT)
    rows = []
    rows.append(cell(lab("研究生简况"), W[0], None, vmerge="restart") + cell(lab("姓  名"), W[1]) +
                cell(val("（待填）", "center"), W[2]) + cell(lab("学  号"), W[3]) + cell(val("（待填）", "center"), W[4]))
    rows.append(cell(lab(""), W[0], None, vmerge="continue") + cell(lab("性  别"), W[1]) +
                cell(val("（待填）", "center"), W[2]) + cell(lab("培养方式"), W[3]) +
                cell(val("□ 全日制   □ 非全日制", "center"), W[4]))
    rows.append(cell(lab("学位申请成果类型"), W[0]) +
                cell(val("☑ 专业学位硕士：☑ 专题研究类论文   □ 调研报告   □ 案例分析报告   □ 产品设计（作品创作）   □ 方案设计   □ 其他"
                         "（成果类型请与导师确认后勾选）"), sum(W[1:]), span=4))
    rows.append(cell(lab("学位申请成果题目"), W[0], None, vmerge="restart") + cell(lab("中  文"), W[1]) +
                cell(val(TITLE_CN), sum(W[2:]), span=3))
    rows.append(cell(lab(""), W[0], None, vmerge="continue") + cell(lab("英  文"), W[1]) +
                cell(val(TITLE_EN), sum(W[2:]), span=3))
    abs_xml = "".join(para(run(t, size=21), style="AbsText") for t in ABSTRACT)
    rows.append(cell(lab("学位申请成果摘要和关键词"), W[0], None, vmerge="restart") + cell(lab("摘  要"), W[1]) +
                cell(abs_xml, sum(W[2:]), span=3, valign="top"))
    rows.append(cell(lab(""), W[0], None, vmerge="continue") + cell(lab("中文关键词"), W[1]) +
                cell(val(KEYWORDS_CN), sum(W[2:]), span=3))
    rows.append(cell(lab(""), W[0], None, vmerge="continue") + cell(lab("英文关键词"), W[1]) +
                cell(val(KEYWORDS_EN), sum(W[2:]), span=3))
    rows.append(cell(lab("选题来源"), W[0]) + cell(val(SOURCE), sum(W[1:]), span=4))
    body = "".join(f"<w:tr><w:trPr><w:cantSplit/></w:trPr>{r}</w:tr>" for r in rows)
    xml = para(run("一、简况", font_cn="黑体", size=32, bold=True), style="Heading1", ind_first=NO_INDENT,
               spacing='<w:spacing w:before="120" w:after="120" w:line="360" w:lineRule="auto"/>')
    xml += tbl(body, W)
    Estimate.lines += 26
    return xml


def signature():
    xml = para("", ind_first=NO_INDENT)
    for t in ["研究生本人签名：", "校内导师（主导师）签名：", "实践导师签名："]:
        xml += para(run(t, size=24), ind_first='<w:ind w:left="3800" w:firstLine="0" w:firstLineChars="0"/>',
                    spacing='<w:spacing w:before="120" w:after="120" w:line="400" w:lineRule="auto"/>')
    xml += para(run("年        月        日", size=24), jc="right", ind_first='<w:ind w:right="600" w:firstLine="0" w:firstLineChars="0"/>',
                spacing='<w:spacing w:before="120" w:after="120" w:line="400" w:lineRule="auto"/>')
    return xml


# ============================================================ 组装
def build(out_path, db=False):
    """db=True：生成“含数据库设计”版本（content_*_db.md + figures_db.py 生成的插图）"""
    global ABSTRACT
    if db:
        ABSTRACT = ABSTRACT_DB
    blocks = parse(["content_1.md", "content_2_db.md" if db else "content_2.md",
                    "content_3_db.md" if db else "content_3.md"])
    Ctx.figs, Ctx.tabs, Ctx.cites = number_everything(blocks)
    body = cover() + section_break_cover() + summary_table()
    PAGE = para('<w:r><w:br w:type="page"/></w:r>', ind_first=NO_INDENT)
    BOX_MIN = {"四": 4000}            # 预期成果方框的最小高度（约 6 cm），与范例相同留出书写空间
    cur, cur_key = None, None         # 当前方框内容

    def close():
        nonlocal body, cur
        if cur is not None:
            if cur_key == "五":
                cur += signature()
            body += box(cur, BOX_MIN.get(cur_key))
            body += para("", ind_first=NO_INDENT,
                         spacing='<w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/>')
        cur = None

    for b in blocks:
        k = b[0]
        if k == "h1":
            close()
            cur_key = b[1][:1]
            if cur_key in ("二", "三", "四", "五"):    # 与范例一致：每部分另起一页
                body += PAGE
            body += para(run(b[1], font_cn="黑体", size=32, bold=True), style="Heading1", ind_first=NO_INDENT,
                         spacing='<w:spacing w:before="120" w:after="120" w:line="360" w:lineRule="auto"/>')
            Estimate.lines += 2
            cur = ""
            continue
        x = ""
        if k == "h2":
            t = re.sub(r"^(\d+) ", r"\1．", b[1])
            x = para(inline(t, size=24, font_cn="宋体", bold=True), style="Heading2", ind_first=NO_INDENT)
            Estimate.lines += 1.4
        elif k == "h3":
            x = para(inline(b[1], size=24, font_cn="宋体", bold=True), style="Heading3", ind_first=NO_INDENT)
            Estimate.lines += 1.3
        elif k == "h4":
            x = para(inline(b[1], size=24, font_cn="宋体", bold=True), style="Heading4", ind_first=NO_INDENT)
            Estimate.lines += 1.2
        elif k == "prompt":
            x = prompt_box(b[1])
        elif k == "p":
            x = para(inline(b[1]), style="BodyText")
            Estimate.add_text(b[1])
        elif k == "fig":
            x = figure(*b[1:])
        elif k == "table":
            x = table(*b[1:])
        elif k == "eq":
            x = equation(b[1], b[2])
        elif k == "code":
            x = code_block(b[1])
        elif k == "refs":
            x = references()
        elif k == "pagebreak":
            x = PAGE
        if cur is None:
            body += x
        else:
            cur += x
    close()
    sect = ('<w:sectPr><w:footerReference w:type="default" r:id="rIdFooter1"/><w:pgSz w:w="11906" w:h="16838"/>'
            '<w:pgMar w:top="1440" w:right="1800" w:bottom="1440" w:left="1800" w:header="851" w:footer="992" w:gutter="0"/>'
            '<w:pgNumType w:start="1"/><w:cols w:space="425"/></w:sectPr>')
    ns = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
          'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
          'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
          'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
          'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"')
    document = f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document {ns}><w:body>{body}{sect}</w:body></w:document>'

    rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rIdStyles" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
            '<Relationship Id="rIdSettings" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/settings" Target="settings.xml"/>'
            '<Relationship Id="rIdFooter1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>')
    for i, (fname, _) in enumerate(Media.items, 1):
        rels += (f'<Relationship Id="rIdImg{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" '
                 f'Target="media/image{i}.png"/>')
    rels += "</Relationships>"

    def style(sid, name, ppr, rpr_xml, based="Normal", outline=None, next_=None):
        o = f'<w:outlineLvl w:val="{outline}"/>' if outline is not None else ""
        nx = f'<w:next w:val="{next_}"/>' if next_ else ""
        return (f'<w:style w:type="paragraph" w:styleId="{sid}"><w:name w:val="{name}"/><w:basedOn w:val="{based}"/>{nx}'
                f'<w:qFormat/><w:pPr>{ppr}{o}</w:pPr>{rpr_xml}</w:style>')
    font = lambda cn, sz, b=False: rpr(font_cn=cn, size=sz, bold=b)
    styles = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
              '<w:docDefaults><w:rPrDefault><w:rPr><w:sz w:val="24"/><w:szCs w:val="24"/></w:rPr></w:rPrDefault><w:pPrDefault><w:pPr><w:widowControl w:val="0"/>'
              '<w:spacing w:after="0" w:line="360" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>'
              '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/>'
              '<w:pPr><w:jc w:val="both"/></w:pPr>' + rpr() + '</w:style>'
              + style("BodyText", "正文首行缩进", '<w:spacing w:before="60" w:after="0" w:line="360" w:lineRule="auto"/>'
                      '<w:ind w:firstLineChars="200" w:firstLine="480"/><w:jc w:val="both"/>', rpr())
              + style("Heading1", "heading 1", '<w:keepNext/><w:keepLines/><w:spacing w:before="240" w:after="180" '
                      'w:line="360" w:lineRule="auto"/>', font("黑体", 32, True), outline=0, next_="BodyText")
              + style("Heading2", "heading 2", '<w:keepNext/><w:keepLines/><w:spacing w:before="200" w:after="80" '
                      'w:line="360" w:lineRule="auto"/>', font("宋体", 24, True), outline=1, next_="BodyText")
              + style("Heading3", "heading 3", '<w:keepNext/><w:keepLines/><w:spacing w:before="120" w:after="60" '
                      'w:line="360" w:lineRule="auto"/>', font("宋体", 24, True), outline=2, next_="BodyText")
              + style("Heading4", "heading 4", '<w:keepNext/><w:keepLines/><w:spacing w:before="80" w:after="40" '
                      'w:line="360" w:lineRule="auto"/>', font("宋体", 24, True), outline=3, next_="BodyText")
              + style("Caption", "caption", '<w:spacing w:before="60" w:after="160" w:line="240" w:lineRule="auto"/>'
                      '<w:jc w:val="center"/>', font("宋体", 21))
              + style("TableText", "表格文字", '<w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/>',
                      font("宋体", 21))
              + style("AbsText", "摘要文字", '<w:spacing w:before="0" w:after="0" w:line="276" w:lineRule="auto"/>'
                      '<w:ind w:firstLineChars="200" w:firstLine="420"/><w:jc w:val="both"/>', font("宋体", 21))
              + style("Code", "代码", '<w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/>',
                      rpr(font_cn="宋体", font_en="Consolas", size=18))
              + style("RefItem", "参考文献", '<w:spacing w:before="0" w:after="20" w:line="276" w:lineRule="auto"/>'
                      '<w:ind w:left="480" w:hanging="480"/><w:jc w:val="both"/>', font("宋体", 21))
              + '</w:styles>')
    settings = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:settings xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                '<w:defaultTabStop w:val="420"/><w:characterSpacingControl w:val="compressPunctuation"/>'
                '<w:compat><w:compatSetting w:name="compatibilityMode" w:uri="http://schemas.microsoft.com/office/word" w:val="15"/></w:compat>'
                '</w:settings>')
    footer = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
              '<w:p><w:pPr><w:jc w:val="center"/></w:pPr>' + '<w:r><w:fldChar w:fldCharType="begin"/></w:r>'
              '<w:r><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate"/></w:r>'
              + run("1", size=21) + '<w:r><w:fldChar w:fldCharType="end"/></w:r></w:p></w:ftr>')
    ctypes = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
              '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
              '<Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/>'
              '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
              '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
              '<Override PartName="/word/settings.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.settings+xml"/>'
              '<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>'
              '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
              '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>'
              '</Types>')
    root_rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                 '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
                 '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
                 '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>'
                 '</Relationships>')
    now = datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
    core = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
            'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
            f'<dc:title>{escape(TITLE_CN)} 开题报告</dc:title><dc:creator></dc:creator>'
            f'<dcterms:created xsi:type="dcterms:W3CDTF">{now}</dcterms:created><dcterms:modified xsi:type="dcterms:W3CDTF">{now}</dcterms:modified>'
            '</cp:coreProperties>')
    app = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">'
           '<Application>Microsoft Office Word</Application></Properties>')

    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ctypes)
        z.writestr("_rels/.rels", root_rels)
        z.writestr("docProps/core.xml", core)
        z.writestr("docProps/app.xml", app)
        z.writestr("word/document.xml", document)
        z.writestr("word/styles.xml", styles)
        z.writestr("word/settings.xml", settings)
        z.writestr("word/footer1.xml", footer)
        z.writestr("word/_rels/document.xml.rels", rels)
        for i, (_, path) in enumerate(Media.items, 1):
            z.write(path, f"word/media/image{i}.png")

    body_chars = sum(len(re.sub(r"\s", "", b[1])) for b in blocks if b[0] == "p")
    print(f"已生成 {out_path}")
    print(f"图 {len(Ctx.figs)} 幅，表 {len(Ctx.tabs)} 个，参考文献 {len(Ctx.cites)} 篇"
          f"（中文 {sum(1 for k in Ctx.cites if re.search(r'[一-龥]', REFS[k][:4]))} 篇）")
    print(f"正文段落字符数约 {body_chars}；估算正文页数（不含封面与说明页）约 {Estimate.pages():.1f} 页")
    unused = [k for k in REFS if k not in Ctx.cites]
    if unused:
        print("未引用的文献键：", unused)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--db"]
    build(args[0] if args else os.path.join(HERE, "..", "开题报告.docx"), db="--db" in sys.argv)
