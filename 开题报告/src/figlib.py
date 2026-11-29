# -*- coding: utf-8 -*-
"""figlib.py —— 生成论文风格 SVG 图（UML/架构/流程），再经 AppKit 转为 PNG。仅依赖标准库。"""
import math
import os
import subprocess
from xml.sax.saxutils import escape

FONT = "PingFang SC"
BOLD_FONT = "PingFang SC Semibold"
MONO = "Menlo"

# 黑白（灰度）配色：UML 图一律黑线白底，仅用浅灰区分强调块
BLUE = ("#FFFFFF", "#000000")
GREEN = ("#FFFFFF", "#000000")
YELLOW = ("#FFFFFF", "#000000")
ORANGE = ("#EDEDED", "#000000")
RED = ("#D9D9D9", "#000000")
PURPLE = ("#F2F2F2", "#000000")
GRAY = ("#F7F7F7", "#000000")
WHITE = ("#FFFFFF", "#000000")
DARK = ("#E0E0E0", "#000000")


def tw(s, size):
    """估算文本宽度（像素）"""
    w = 0.0
    for ch in s:
        w += size if ord(ch) > 0x2E80 else size * 0.58
    return w


class Fig:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.el = [f'<rect x="0" y="0" width="{w}" height="{h}" fill="#FFFFFF"/>']

    # ---------------- 基本图元 ----------------
    def rect(self, x, y, w, h, fill="#fff", stroke="#333", sw=1.5, rx=6, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.el.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" '
                       f'stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def text(self, x, y, s, size=14, anchor="middle", color="#111", bold=False, mono=False, italic=False):
        fam = MONO if mono else (BOLD_FONT if bold else FONT)
        st = ' font-style="italic"' if italic else ""
        self.el.append(f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" text-anchor="{anchor}" '
                       f'fill="{color}"{st}>{escape(s)}</text>')

    def mtext(self, cx, cy, lines, size=14, anchor="middle", color="#111", bold_first=False, lh=1.35, mono=False):
        if isinstance(lines, str):
            lines = lines.split("\n")
        n = len(lines)
        step = size * lh
        y0 = cy - (n - 1) * step / 2 + size * 0.35
        for i, s in enumerate(lines):
            self.text(cx, y0 + i * step, s, size, anchor, color, bold=(bold_first and i == 0), mono=mono)

    def box(self, x, y, w, h, label, color=BLUE, size=14, rx=6, bold_first=False, dash=None, sw=1.5):
        self.rect(x, y, w, h, color[0], color[1], sw, rx, dash)
        self.mtext(x + w / 2, y + h / 2, label, size, bold_first=bold_first)
        return (x, y, w, h)

    def ellipse(self, cx, cy, rx, ry, label, color=YELLOW, size=14):
        self.el.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{color[0]}" stroke="{color[1]}" '
                       f'stroke-width="1.5"/>')
        self.mtext(cx, cy, label, size)

    def circle(self, cx, cy, r, fill="#000", stroke="#000", sw=1.5):
        self.el.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def polygon(self, pts, fill="#333", stroke=None, sw=1.2):
        p = " ".join(f"{a:.1f},{b:.1f}" for a, b in pts)
        s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
        self.el.append(f'<polygon points="{p}" fill="{fill}"{s}/>')

    def line(self, pts, color="#333", sw=1.6, dash=None, head="filled", tail=None, label=None, lpos=0.5,
             lsize=12, loff=(0, -6), lanchor="middle", lcolor="#333"):
        """折线；head: filled|open|triangle|none；tail: diamond|odiamond|None"""
        d = f' stroke-dasharray="{dash}"' if dash else ""
        p = " ".join(f"{a:.1f},{b:.1f}" for a, b in pts)
        self.el.append(f'<polyline points="{p}" fill="none" stroke="{color}" stroke-width="{sw}"{d}/>')
        if head and head != "none":
            self._head(pts[-2], pts[-1], head, color)
        if tail:
            self._head(pts[1], pts[0], tail, color)
        if label:
            # 标签放在总长 lpos 处
            segs = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
            total = sum(math.dist(a, b) for a, b in segs)
            target, acc = total * lpos, 0.0
            for a, b in segs:
                L = math.dist(a, b)
                if acc + L >= target and L > 0:
                    t = (target - acc) / L
                    x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                    for i, s in enumerate(label.split("\n")):
                        self.text(x + loff[0], y + loff[1] + i * (lsize + 3), s, lsize, lanchor, lcolor)
                    break
                acc += L

    def _head(self, a, b, kind, color):
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        L, W = 11, 5.5
        def pt(dl, dw):
            return (b[0] - dl * math.cos(ang) - dw * math.sin(ang), b[1] - dl * math.sin(ang) + dw * math.cos(ang))
        if kind == "filled":
            self.polygon([b, pt(L, W), pt(L, -W)], fill="#000000")
        elif kind == "open":
            p1, p2 = pt(L, W), pt(L, -W)
            self.el.append(f'<polyline points="{p1[0]:.1f},{p1[1]:.1f} {b[0]:.1f},{b[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}" '
                           f'fill="none" stroke="{color}" stroke-width="1.6"/>')
        elif kind == "triangle":  # UML 泛化/实现：空心三角
            self.polygon([b, pt(15, 8), pt(15, -8)], fill="#fff", stroke=color, sw=1.5)
        elif kind in ("diamond", "odiamond"):
            p1, p2, p3 = pt(9, 6), pt(18, 0), pt(9, -6)
            self.polygon([b, p1, p2, p3], fill="#000000" if kind == "diamond" else "#fff", stroke=color, sw=1.5)

    # ---------------- 复合图元 ----------------
    def actor(self, x, y, label, size=14):
        self.circle(x, y, 11, fill="#fff", stroke="#222")
        self.el.append(f'<path d="M{x},{y+11} L{x},{y+45} M{x-20},{y+23} L{x+20},{y+23} M{x},{y+45} L{x-15},{y+70} '
                       f'M{x},{y+45} L{x+15},{y+70}" stroke="#222" stroke-width="1.8" fill="none"/>')
        for i, s in enumerate(label.split("\n")):
            self.text(x, y + 90 + i * (size + 3), s, size)

    def classbox(self, x, y, w, name, attrs=(), methods=(), stereo=None, color=BLUE, size=12):
        lh = size + 5
        head_h = lh * (2 if stereo else 1) + 8
        a_h = max(1, len(attrs)) * lh + 6
        m_h = max(1, len(methods)) * lh + 6
        h = head_h + a_h + m_h
        self.rect(x, y, w, h, "#FFFFFF", color[1], 1.5, 0)
        self.rect(x, y, w, head_h, color[0], color[1], 1.5, 0)
        cy = y + 4
        if stereo:
            self.text(x + w / 2, cy + lh - 4, f"«{stereo}»", size - 1, italic=True)
            cy += lh
        self.text(x + w / 2, cy + lh - 4, name, size + 1, bold=True)
        yy = y + head_h
        self.el.append(f'<line x1="{x}" y1="{yy+a_h}" x2="{x+w}" y2="{yy+a_h}" stroke="{color[1]}" stroke-width="1.2"/>')
        for i, s in enumerate(attrs):
            self.text(x + 6, yy + 4 + (i + 1) * lh - 4, s, size, "start", mono=True)
        for i, s in enumerate(methods):
            self.text(x + 6, yy + a_h + 4 + (i + 1) * lh - 4, s, size, "start", mono=True)
        return (x, y, w, h)

    def lifeline(self, x, top, bottom, name, color=BLUE, w=None, size=13):
        w = w or max(96, tw(name, size) + 18)
        self.box(x - w / 2, top, w, 36, name, color, size)
        self.line([(x, top + 36), (x, bottom)], color="#888", sw=1.2, dash="6,4", head="none")

    def activation(self, x, y1, y2, color="#FFFFFF"):
        self.rect(x - 6, y1, 12, y2 - y1, color, "#555", 1.2, 0)

    def msg(self, x1, x2, y, label, ret=False, size=12, color="#222"):
        if x1 == x2:  # 自调用
            self.line([(x1 + 6, y), (x1 + 46, y), (x1 + 46, y + 18), (x1 + 8, y + 18)], color=color, sw=1.3,
                      head="filled")
            self.text(x1 + 52, y + 13, label, size, "start", color)
            return
        self.line([(x1, y), (x2, y)], color=color, sw=1.3, dash="5,4" if ret else None,
                  head="open" if ret else "filled")
        self.text((x1 + x2) / 2, y - 6, label, size, color=color)

    def state(self, x, y, w, h, name, sub=None, color=BLUE):
        self.rect(x, y, w, h, color[0], color[1], 1.6, 14)
        if sub:
            self.text(x + w / 2, y + 24, name, 15, bold=True)
            self.el.append(f'<line x1="{x}" y1="{y+34}" x2="{x+w}" y2="{y+34}" stroke="{color[1]}" stroke-width="1"/>')
            self.mtext(x + w / 2, y + 34 + (h - 34) / 2, sub, 12)
        else:
            self.mtext(x + w / 2, y + h / 2, name, 15)

    def note(self, x, y, w, h, lines, size=12):
        f = 12
        self.polygon([(x, y), (x + w - f, y), (x + w, y + f), (x + w, y + h), (x, y + h)], fill="#FFFDE7",
                     stroke="#B0A060", sw=1.2)
        if isinstance(lines, str):
            lines = lines.split("\n")
        for i, s in enumerate(lines):
            self.text(x + 8, y + 18 + i * (size + 4), s, size, "start")

    # ---------------- 输出 ----------------
    @staticmethod
    def _mono(svg):
        """把残留的彩色属性统一转为黑白：线条与文字为黑色，彩色填充转为白色或浅灰"""
        import re

        def rgb(h):
            h = h.lstrip("#")
            if len(h) == 3:
                h = "".join(c * 2 for c in h)
            return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)

        def gray(h):
            r, g, b = rgb(h)
            return r == g == b

        def white(h):
            return rgb(h) == (255, 255, 255)

        svg = re.sub(r'stroke="(#[0-9A-Fa-f]{3,6})"',
                     lambda m: 'stroke="%s"' % ("#FFFFFF" if white(m.group(1)) else ("#000000" if not gray(m.group(1)) or
                                                                                      rgb(m.group(1))[0] < 120 else m.group(1))),
                     svg)
        svg = re.sub(r'(<text[^>]*?)fill="(#[0-9A-Fa-f]{3,6})"',
                     lambda m: m.group(1) + 'fill="%s"' % ("#FFFFFF" if white(m.group(2)) else
                                                           ("#000000" if not gray(m.group(2)) else m.group(2))), svg)

        def shape_fill(m):
            h = m.group(1)
            if gray(h):
                return m.group(0)
            r, g, b = rgb(h)
            lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255
            return 'fill="%s"' % ("#FFFFFF" if lum > 0.75 else ("#E6E6E6" if lum > 0.45 else "#000000"))
        return re.sub(r'fill="(#[0-9A-Fa-f]{3,6})"', shape_fill, svg)

    def save(self, path_png, svg2png, scale=2.0):
        crop = getattr(self, "crop", None)          # (x0, y0, w, h)：裁掉画布四周的空白
        if crop:
            x0, y0, w, h = crop
            svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
                   f'<rect x="0" y="0" width="{w}" height="{h}" fill="#FFFFFF"/>'
                   f'<g transform="translate({-x0},{-y0})">' + "".join(self.el) + "</g></svg>")
        else:
            svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                   f'viewBox="0 0 {self.w} {self.h}">' + "".join(self.el) + "</svg>")
        svg = self._mono(svg)
        path_svg = os.path.splitext(path_png)[0] + ".svg"
        with open(path_svg, "w", encoding="utf-8") as f:
            f.write(svg)
        subprocess.run([svg2png, path_svg, path_png, str(scale)], check=True, capture_output=True)
        return path_png
