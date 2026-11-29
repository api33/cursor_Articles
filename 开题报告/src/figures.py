# -*- coding: utf-8 -*-
"""figures.py —— 开题报告全部插图（黑白 UML，第三版：放大字号，补充包图/组件图/MVC 类图/ERD/活动图）
运行：python3 figures.py <svg2png 可执行文件> <输出目录> [只渲染的关键字...]
字号约定：画布宽约 960 px、按 14.6 cm 插入时，17 px ≈ 7.5 pt，15 px ≈ 6.6 pt。"""
import math
import os
import sys

from figlib import Fig, GRAY, WHITE, DARK, ORANGE, RED

T, F, S, M = 18, 17, 15, 15   # 标题 / 正文 / 标注 / 等宽


# ================================================================ 通用图元
def diamond(f, cx, cy, w, h, label="", size=S):
    f.polygon([(cx, cy - h / 2), (cx + w / 2, cy), (cx, cy + h / 2), (cx - w / 2, cy)], fill="#FFFFFF",
              stroke="#000000", sw=1.5)
    if label:
        f.mtext(cx, cy, label, size)


def act(f, x, y, w, h, text, size=F, fill="#FFFFFF"):
    f.rect(x, y, w, h, fill, "#000", 1.5, 18)
    f.mtext(x + w / 2, y + h / 2, text, size)


def init_node(f, x, y):
    f.circle(x, y, 11, fill="#000", stroke="#000")


def final_node(f, x, y):
    f.circle(x, y, 14, fill="#fff", stroke="#000", sw=1.6)
    f.circle(x, y, 8, fill="#000", stroke="#000")


def package(f, x, y, w, h, name, items, size=S):
    f.rect(x, y - 26, max(110, len(name) * size + 20), 26, "#EEEEEE", "#000", 1.4, 0)
    f.text(x + 10, y - 8, name, size, "start", bold=True)
    f.rect(x, y, w, h, "#FFFFFF", "#000", 1.4, 0)
    for i, s in enumerate(items):
        f.text(x + 12, y + 26 + i * (size + 7), s, size, "start")


def component(f, x, y, w, h, name, size=F):
    f.rect(x, y, w, h, "#FFFFFF", "#000", 1.6, 0)
    ix, iy = x + w - 30, y + 8
    f.rect(ix, iy, 20, 24, "#FFFFFF", "#000", 1.2, 0)
    f.rect(ix - 5, iy + 5, 10, 5, "#FFFFFF", "#000", 1.2, 0)
    f.rect(ix - 5, iy + 14, 10, 5, "#FFFFFF", "#000", 1.2, 0)
    f.text(x + w / 2 - 10, y + 26, "«component»", 13, italic=True)
    f.mtext(x + w / 2 - 6, y + h / 2 + 12, name, size)


def assembly(f, prov, req, name, loff=(0, -20), anchor="middle"):
    """装配连接：提供方 —○ 接口 ◡— 需求方"""
    (x1, y1), (x2, y2) = prov, req
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    L = math.dist(prov, req) or 1
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    r = 9
    f.line([(x1, y1), (cx - ux * r, cy - uy * r)], head="none", sw=1.4)
    f.circle(cx, cy, r, fill="#fff", stroke="#000", sw=1.4)
    sr = 15
    sx, sy = cx + ux * 4, cy + uy * 4
    px, py = -uy, ux
    a1 = (sx + px * sr, sy + py * sr)
    a2 = (sx - px * sr, sy - py * sr)
    f.el.append(f'<path d="M {a1[0]:.1f} {a1[1]:.1f} A {sr} {sr} 0 0 0 {a2[0]:.1f} {a2[1]:.1f}" fill="none" '
                f'stroke="#000" stroke-width="1.4"/>')
    f.line([(sx + ux * sr, sy + uy * sr), (x2, y2)], head="none", sw=1.4)
    f.text(cx + loff[0], cy + loff[1], name, S, anchor)


def node3d(f, x, y, w, h, title, d=14):
    f.polygon([(x, y), (x + d, y - d), (x + w + d, y - d), (x + w, y)], fill="#F2F2F2", stroke="#000", sw=1.4)
    f.polygon([(x + w, y), (x + w + d, y - d), (x + w + d, y + h - d), (x + w, y + h)], fill="#E6E6E6", stroke="#000",
              sw=1.4)
    f.rect(x, y, w, h, "#FFFFFF", "#000", 1.4, 0)
    f.text(x + w / 2, y + 24, "«device»  " + title if title.startswith("雷达") else title, F, bold=True)


def artifact(f, x, y, w, h, name, size=S):
    f.rect(x, y, w, h, "#FFFFFF", "#000", 1.3, 0)
    f.polygon([(x + w - 16, y + 4), (x + w - 6, y + 4), (x + w - 6, y + 16)], fill="#FFFFFF", stroke="#000", sw=1)
    f.mtext(x + w / 2, y + h / 2 + 2, name, size)


def entity(f, x, y, w, name, attrs, size=S):
    lh = size + 8
    h = 34 + len(attrs) * lh + 8
    f.rect(x, y, w, h, "#FFFFFF", "#000", 1.5, 0)
    f.rect(x, y, w, 34, "#EEEEEE", "#000", 1.5, 0)
    f.text(x + w / 2, y + 23, name, F, bold=True)
    for i, a in enumerate(attrs):
        f.text(x + 10, y + 34 + (i + 1) * lh - 4, a, size, "start")
    return (x, y, w, h)


def classbox(f, x, y, w, name, members=(), stereo=None, size=M):
    lh = size + 6
    head = 30 + (20 if stereo else 0)
    body = max(1, len(members)) * lh + 10
    f.rect(x, y, w, head + body, "#FFFFFF", "#000", 1.5, 0)
    f.rect(x, y, w, head, "#F2F2F2", "#000", 1.5, 0)
    cy = y + 4
    if stereo:
        f.text(x + w / 2, cy + 15, f"«{stereo}»", 13, italic=True)
        cy += 20
    f.text(x + w / 2, cy + 20, name, F - 1, bold=True)
    for i, s in enumerate(members):
        f.text(x + 8, y + head + 4 + (i + 1) * lh - 4, s, size, "start", mono=True)
    return (x, y, w, head + body)


def lifeline(f, x, top, bottom, name, w=130, size=S):
    f.rect(x - w / 2, top, w, 44, "#F2F2F2", "#000", 1.4, 0)
    f.mtext(x, top + 22, name, size)
    f.line([(x, top + 44), (x, bottom)], color="#888888", sw=1.2, dash="6,4", head="none")


def frag(f, x, y, w, h, tag):
    f.rect(x, y, w, h, "none", "#000", 1.2, 0)
    tw = len(tag) * 9 + 18
    f.polygon([(x, y), (x + tw, y), (x + tw, y + 14), (x + tw - 8, y + 22), (x, y + 22)], fill="#EEEEEE", stroke="#000",
              sw=1.2)
    f.text(x + 6, y + 16, tag, 13, "start")


def msg(f, x1, x2, y, label, ret=False, size=S):
    if x1 == x2:
        f.line([(x1 + 6, y), (x1 + 50, y), (x1 + 50, y + 20), (x1 + 8, y + 20)], sw=1.3, head="filled")
        f.text(x1 + 56, y + 15, label, size, "start")
        return
    f.line([(x1, y), (x2, y)], sw=1.3, dash="6,4" if ret else None, head="open" if ret else "filled")
    f.text((x1 + x2) / 2, y - 7, label, size)


def state(f, x, y, w, h, name, sub, fill="#FFFFFF"):
    f.rect(x, y, w, h, fill, "#000", 1.6, 16)
    f.text(x + w / 2, y + 27, name, F, bold=True)
    f.el.append(f'<line x1="{x}" y1="{y+38}" x2="{x+w}" y2="{y+38}" stroke="#000" stroke-width="1"/>')
    f.mtext(x + w / 2, y + 38 + (h - 38) / 2, sub, S)


def ucase(f, cx, cy, text, rx=128, ry=29):
    f.ellipse(cx, cy, rx, ry, text, WHITE, F - 1)


def uc_frame(f, x, y, w, h, title):
    f.rect(x, y, w, h, "#FFFFFF", "#000", 1.6, 4)
    f.text(x + w / 2, y + 28, title, T, bold=True)


def assoc_line(f, a, b):
    f.line([a, b], head="none", sw=1.3)


def incl(f, a, b, text="«include»", lpos=0.5, loff=(0, -6)):
    f.line([a, b], dash="6,4", sw=1.2, head="open", label=text, lpos=lpos, loff=loff, lsize=13)


# ================================================================ 二、典型跟踪流程与改造位置
def fig_platform(out, conv):
    f = Fig(960, 500)
    f.rect(10, 10, 940, 200, "#FFFFFF", "#000", 1.4, 8, dash="7,4")
    f.text(24, 38, "典型雷达目标跟踪处理流程（传统实现）", S, "start")
    f.text(936, 38, "深灰：引入智能跟踪模型的环节", S, "end")
    names = [("雷达点迹\n输入", WHITE), ("点迹\n预处理", WHITE), ("点迹-航迹\n关联\n（GNN 等）", RED),
             ("状态滤波\n（卡尔曼滤波）", RED), ("航迹管理\n起始 / 撤销", WHITE), ("航迹\n输出", WHITE)]
    xs = [25 + i * 155 for i in range(6)]
    for x, (s, c) in zip(xs, names):
        f.box(x, 70, 130, 100, s, c, F - 1)
    for i in range(5):
        f.line([(xs[i] + 130, 120), (xs[i + 1], 120)])
    f.rect(10, 290, 940, 140, "#FFFFFF", "#000", 1.4, 8, dash="7,4")
    f.text(24, 316, "智能跟踪模型（ONNX 格式，可替换）", S, "start")
    f.box(130, 340, 300, 70, "AI 关联模型\n（候选打分 + 无匹配）", GRAY, F - 1)
    f.box(560, 340, 300, 70, "AI 滤波模型\n（Transformer 编码器）", GRAY, F - 1)
    f.line([(280, 340), (400, 170)], sw=2, dash="8,5")
    f.line([(710, 340), (555, 170)], sw=2, dash="8,5")
    f.text(350, 268, "关联打分", S, "start")
    f.text(645, 268, "状态估计", S, "start")
    f.text(480, 470, "本课题：以可控、可回退、满足实时性的方式把智能模型组织进跟踪处理流程", S)
    return f.save(out, conv)


# ================================================================ 三、上下文
def fig_context(out, conv):
    f = Fig(960, 520)
    f.rect(330, 160, 300, 190, "#FFFFFF", "#000", 2.0, 8)
    f.text(480, 194, "AITrack 智能跟踪系统", T, bold=True)
    for i, s in enumerate(["报文接入与扫描组帧", "跟踪处理（关联 · 滤波 · 航迹管理）", "智能推理服务", "航迹分发 · 显控 · 录取回放"]):
        f.text(480, 228 + i * 30, s, S)
    f.box(340, 18, 280, 60, "模型训练环境\n（训练后导出 ONNX 文件）", GRAY, S)
    f.line([(480, 78), (480, 160)], label="模型文件", lpos=0.5, loff=(40, 5), lsize=S)
    f.box(20, 140, 200, 70, "雷达信号处理与\n点迹录取设备", GRAY, F - 1)
    f.line([(220, 175), (330, 205)])
    f.mtext(262, 118, ["点迹报文（48）", "扇区报文（34）", "UDP 组播"], S)
    f.box(20, 340, 200, 56, "录取文件（*.rec）", GRAY, F - 1)
    f.line([(220, 368), (330, 320)], tail="filled", label="录取 / 回放", lpos=0.5, loff=(0, 26), lsize=S)
    f.box(740, 50, 200, 56, "显控终端", GRAY, F)
    f.box(740, 160, 200, 56, "指挥控制 /\n上级融合系统", GRAY, F - 1)
    f.line([(630, 200), (690, 200), (690, 78), (740, 78)])
    f.line([(690, 188), (740, 188)])
    f.text(700, 140, "航迹报文（62）· UDP", S, "start")
    f.box(740, 310, 200, 70, "宿主跟踪软件\n（插件方式调用）", GRAY, F - 1)
    f.line([(740, 345), (630, 320)], tail="filled", label="C 接口", lpos=0.5, loff=(0, 26), lsize=S)
    f.box(340, 440, 280, 56, "调试与评测人员", GRAY, F)
    f.line([(480, 440), (480, 350)], tail="filled", label="显控界面 / 评测工具", lpos=0.5, loff=(82, 5), lsize=S)
    return f.save(out, conv)


# ================================================================ 三、用例图（4 组）
def fig_ucdata(out, conv):
    f = Fig(960, 450)
    uc_frame(f, 180, 10, 720, 430, "数据接入与录取回放")
    ucs = [(370, 100, "接收点迹报文"), (370, 200, "录取原始报文"), (370, 300, "回放录取文件"), (370, 392, "导入外部数据")]
    for x, y, s in ucs:
        ucase(f, x, y, s, rx=118)
    ucase(f, 720, 200, "解码报文并组帧", rx=130)
    f.actor(80, 50, "雷达设备")
    f.actor(80, 270, "调试人员")
    assoc_line(f, (105, 85), (252, 100))
    for y in (200, 300, 392):
        assoc_line(f, (105, 300), (252, y))
    incl(f, (482, 110), (612, 182), text="«include»", lpos=0.5, loff=(34, -14))
    incl(f, (482, 290), (612, 218), text="«include»", lpos=0.5, loff=(34, 24))
    f.line([(370, 171), (370, 129)], dash="6,4", sw=1.2, head="open", label="«extend»", lpos=0.5, loff=(40, 5), lsize=13)
    return f.save(out, conv)


def fig_uctrack(out, conv):
    f = Fig(960, 450)
    uc_frame(f, 160, 10, 790, 430, "跟踪处理")
    ucase(f, 300, 235, "运行跟踪处理", rx=105)
    mids = [(565, 85, "预处理点迹"), (565, 185, "关联点迹与航迹"), (565, 285, "估计航迹状态"), (565, 385, "管理航迹生命周期")]
    for x, y, s in mids:
        ucase(f, x, y, s, rx=118)
    ucase(f, 830, 235, "执行批量推理", rx=100)
    f.actor(70, 190, "调试人员")
    assoc_line(f, (95, 225), (195, 235))
    for i, (_, y, _) in enumerate(mids):
        incl(f, (405, 235), (447, y + (12 if y < 235 else -12)), text="«include»" if i == 0 else "", lpos=0.6,
             loff=(-36, -6))
    incl(f, (660, 200), (760, 222), text="«include»", lpos=0.5, loff=(0, -8))
    incl(f, (660, 270), (760, 248), text="«include»", lpos=0.5, loff=(0, 22))
    f.note(745, 330, 195, 66, "推理失败或超时时，\n关联与状态估计自动\n降级为传统算法", 14)
    f.line([(830, 264), (830, 330)], dash="3,3", sw=1, head="none")
    return f.save(out, conv)


def fig_ucout(out, conv):
    f = Fig(960, 420)
    uc_frame(f, 200, 10, 560, 400, "航迹输出与分发")
    ucs = [(480, 95, "发送航迹报文"), (480, 175, "导出分析数据"), (480, 255, "调用整帧处理接口"), (480, 335, "调用单航迹滤波接口")]
    for x, y, s in ucs:
        ucase(f, x, y, s, rx=140)
    f.actor(870, 40, "显控终端 /\n上级系统")
    f.actor(90, 120, "评测人员")
    f.actor(870, 250, "宿主跟踪软件")
    assoc_line(f, (845, 80), (620, 95))
    assoc_line(f, (115, 155), (340, 175))
    assoc_line(f, (845, 290), (620, 255))
    assoc_line(f, (845, 290), (620, 335))
    return f.save(out, conv)


def fig_ucdisplay(out, conv):
    f = Fig(960, 450)
    uc_frame(f, 190, 10, 580, 430, "显控调试与评测")
    left = [(370, 85, "显示目标态势"), (370, 160, "查看航迹详情"), (370, 235, "调整系统参数"), (370, 310, "切换处理策略"),
            (370, 385, "查看运行日志")]
    right = [(625, 200, "运行仿真场景"), (625, 280, "执行对比评测"), (625, 360, "导出评测结果")]
    for x, y, s in left:
        ucase(f, x, y, s, rx=112)
    for x, y, s in right:
        ucase(f, x, y, s, rx=112)
    f.actor(75, 170, "调试人员")
    f.actor(880, 230, "评测人员")
    for _, y, _ in left:
        assoc_line(f, (100, 205), (258, y))
    for _, y, _ in right:
        assoc_line(f, (855, 265), (737, y))
    incl(f, (625, 171), (450, 106), text="«include»", lpos=0.5, loff=(30, -6))
    return f.save(out, conv)


# ================================================================ 三、架构 / 包图 / 组件图 / 部署图
def fig_arch(out, conv):
    f = Fig(960, 700)
    f.box(20, 10, 920, 46, "外部系统：雷达点迹录取设备 ｜ 显控终端 ｜ 指挥 / 上级融合系统 ｜ 宿主跟踪软件", GRAY, S)
    bands = [("应用与\n交互层", ["显控调试界面", "跟踪服务程序", "仿真与评测工具", "宿主插件接口"]),
             ("核心跟踪\n引擎层", ["流水线主控", "点迹-航迹关联\nGNN ｜ AI", "状态估计\nKF ｜ AI ｜ AI+KF", "航迹管理"]),
             ("智能推理\n服务层", ["模型管理", "批量推理", "运行时降级", "ONNX Runtime\n后端适配"]),
             ("预处理层", ["极坐标转换", "点迹质检", "航迹历史滑窗", "模型输入构造"]),
             ("数据接入/\n输出层", ["报文接收与\n编解码", "扫描组帧", "录取与回放", "航迹分发与导出"])]
    y0, bh, gap = 72, 96, 16
    for i, (name, mods) in enumerate(bands):
        y = y0 + i * (bh + gap)
        f.rect(20, y, 920, bh, "#FFFFFF", "#000", 1.4, 6)
        f.box(30, y + 12, 120, bh - 24, name, DARK, F - 1, rx=4)
        for k, m in enumerate(mods):
            f.box(165 + k * 192, y + 12, 178, bh - 24, m, WHITE, F - 1, rx=4)
        if i < len(bands) - 1:
            f.line([(500, y + bh + gap), (500, y + bh)], sw=1.5)
            f.line([(460, y + bh), (460, y + bh + gap)], sw=1.5)
    f.line([(460, 56), (460, 72)], sw=1.5)
    f.line([(500, 72), (500, 56)], sw=1.5)
    yb = y0 + 5 * (bh + gap)
    f.box(20, yb, 920, 46, "公共基础设施：配置管理 ｜ 日志 ｜ 计时统计 ｜ 评测指标 ｜ 线性代数", GRAY, S)
    return f.save(out, conv)


def fig_package(out, conv):
    f = Fig(960, 560)
    P = {
        "app": (30, 50, 260, 100, "app 应用层", ["gui 显控调试界面", "apps 跟踪服务 / 工具"]),
        "host": (360, 50, 240, 100, "host 插件接口", ["c_api 稳定 C 接口"]),
        "eval": (670, 50, 260, 100, "eval 仿真评测", ["simulator 场景仿真", "metrics 评测指标"]),
        "io": (30, 240, 260, 124, "io 数据接入/输出", ["protocol 报文协议", "record 录取回放", "io UDP 收发 / 导出"]),
        "core": (360, 240, 240, 124, "core 跟踪引擎", ["engine 流水线主控", "association 关联", "filtering 状态估计",
                                                     ]),
        "track": (670, 240, 260, 100, "track 航迹管理", ["track 航迹实体", "track_manager 生命周期"]),
        "infer": (30, 440, 260, 100, "infer 智能推理", ["inference 后端抽象", "ort_backend ONNX 后端"]),
        "pre": (360, 440, 240, 100, "preprocess 预处理", ["coord 坐标转换", "feature 输入构造"]),
        "common": (670, 440, 260, 100, "common 公共基础", ["config 配置", "log 日志 · linalg 矩阵"]),
    }
    for k, (x, y, w, h, n, it) in P.items():
        package(f, x, y, w, h, n, it)
    dep = lambda a, b: f.line([a, b], dash="6,4", sw=1.3, head="open")
    dep((160, 150), (160, 214))          # app -> io
    dep((290, 110), (360, 300))          # app -> core
    dep((480, 150), (480, 214))          # host -> core
    dep((670, 110), (600, 280))          # eval -> core
    dep((600, 300), (670, 300))          # core -> track
    dep((420, 364), (180, 414))          # core -> infer
    dep((480, 364), (480, 414))          # core -> pre
    dep((290, 300), (360, 320))          # io -> core (Frame)
    f.text(480, 552, "注：各包均依赖 common 公共基础包，图中省略；虚线箭头表示 «use» 依赖", 13)
    return f.save(out, conv)


def fig_component(out, conv):
    f = Fig(1000, 560)
    component(f, 330, 20, 300, 90, "应用控制组件\n（跟踪服务 / 显控工作线程）", F - 1)
    component(f, 730, 20, 210, 90, "插件接口组件", F)
    component(f, 20, 240, 250, 90, "报文接入组件", F)
    component(f, 375, 240, 230, 90, "跟踪引擎组件", F)
    component(f, 750, 240, 230, 90, "航迹分发组件", F)
    component(f, 20, 450, 250, 90, "仿真评测组件", F)
    component(f, 375, 450, 230, 90, "智能推理组件", F)
    seg = lambda pts: f.line(pts, head="none", sw=1.4)
    seg([(145, 240), (145, 65)])
    assembly(f, (145, 65), (330, 65), "IPlotSource", loff=(0, -22))
    assembly(f, (470, 240), (470, 110), "ITrackerControl", loff=(-26, 5), anchor="end")
    seg([(580, 240), (580, 175), (835, 175)])
    assembly(f, (835, 175), (835, 110), "ITrackerControl", loff=(16, 5), anchor="start")
    assembly(f, (750, 285), (605, 285), "IEngineObserver", loff=(0, -22))
    seg([(145, 450), (145, 395)])
    assembly(f, (145, 395), (420, 395), "IEngineObserver", loff=(0, -22))
    seg([(420, 395), (420, 330)])
    assembly(f, (490, 450), (490, 330), "IInferenceBackend", loff=(16, 5), anchor="start")
    f.line([(940, 65), (962, 65)], head="none", sw=1.4)
    f.circle(971, 65, 9, fill="#fff", stroke="#000", sw=1.4)
    f.text(970, 98, "C 接口", S)
    return f.save(out, conv)


def fig_deploy(out, conv):
    f = Fig(960, 560)
    node3d(f, 20, 60, 230, 220, "雷达站")
    artifact(f, 40, 110, 190, 60, "点迹录取设备", S)
    artifact(f, 40, 190, 190, 60, "aitrack_replay\n（测试时替代）", S)
    node3d(f, 300, 60, 340, 470, "跟踪服务器")
    artifact(f, 320, 110, 300, 60, "aitrack_run\n跟踪服务进程", S)
    artifact(f, 320, 195, 300, 60, "aitrack_core 核心库", S)
    artifact(f, 320, 280, 140, 60, "onnxruntime", S)
    artifact(f, 480, 280, 140, 60, "models/*.onnx", S)
    artifact(f, 320, 365, 140, 60, "aitrack.ini\n配置文件", S)
    artifact(f, 480, 365, 140, 60, "*.rec\n录取文件", S)
    artifact(f, 320, 450, 300, 60, "aitrack_gui 显控调试界面", S)
    node3d(f, 700, 60, 240, 150, "显控 / 上级系统")
    artifact(f, 720, 110, 200, 70, "显控软件 /\n融合处理软件", S)
    node3d(f, 700, 270, 240, 260, "宿主软件主机")
    artifact(f, 720, 320, 200, 50, "宿主跟踪软件", S)
    artifact(f, 720, 390, 200, 50, "插件适配层", S)
    artifact(f, 720, 460, 200, 50, "aitrack_host.dll", S)
    f.line([(250, 150), (300, 150)], head="none", sw=1.6, label="«UDP»", lpos=0.5, loff=(0, -8), lsize=13)
    f.line([(640, 135), (700, 135)], head="none", sw=1.6, label="«UDP»", lpos=0.5, loff=(0, -8), lsize=13)
    f.line([(820, 370), (820, 390)], dash="5,3")
    f.line([(820, 440), (820, 460)], dash="5,3")
    return f.save(out, conv)


# ================================================================ 三、MVC 类图
def fig_class(out, conv):
    f = Fig(1000, 1125)
    for y, h, t in [(10, 305, "视图 / 接口类（V）"), (345, 445, "业务逻辑控制类（C）"), (815, 300, "数据实体类（M）")]:
        f.rect(10, y, 980, h, "#FFFFFF", "#000", 1.2, 0, dash="8,5")
        f.text(24, y + 24, t, F, "start", bold=True)
    # V
    classbox(f, 40, 50, 200, "UdpPlotSource", ["+next(frame)", "+setRecorder(r)"], "boundary")
    classbox(f, 40, 195, 200, "RecordPlotSource", ["+next(frame)"], "boundary")
    classbox(f, 265, 50, 210, "MainWindow", ["+onFrame(report)", "+requestParam()"], "boundary")
    classbox(f, 265, 195, 210, "PpiView", ["+setFrame(report)", "+trackSelected()"], "boundary")
    classbox(f, 520, 50, 210, "UdpTrackSender", ["+onFrame(report)"], "boundary")
    classbox(f, 765, 50, 220, "CApi", ["ait_process_frame()", "ait_filter_window()", "ait_set_param()"], "boundary")
    # C
    classbox(f, 40, 400, 200, "FrameAssembler", ["+push(block)", "+pop(frame)"], "control")
    classbox(f, 265, 400, 210, "EngineWorker", ["+tick()", "+setParam(k, v)", "+setMode(a, f)"], "control")
    classbox(f, 500, 400, 220, "TrackerEngine", ["+process(frame)", "+setAssocMode(m)", "+setFilterMode(m)",
                                                  "+updateParams(cfg)"], "control")
    classbox(f, 765, 400, 220, "IAssociator", ["+associate()"], "interface")
    classbox(f, 800, 520, 185, "GnnAssociator", [])
    classbox(f, 800, 600, 185, "AiAssociator", [])
    classbox(f, 265, 600, 210, "TrackManager", ["+spawn(plots)"], "control")
    classbox(f, 500, 600, 220, "FilterStage", ["+estimate(tracks, t)"], "control")
    classbox(f, 765, 690, 220, "IInferenceBackend", ["+run(inputs, outputs)"], "interface")
    # M
    classbox(f, 40, 860, 200, "Plot", ["plot_id, time_ms", "range, az, el", "dop, snr"], "entity")
    classbox(f, 290, 860, 200, "Frame", ["index, time_ms", "plots: Plot[*]"], "entity")
    classbox(f, 520, 860, 220, "Track", ["id, status", "kf, guard", "history: Plot[*]"], "entity")
    classbox(f, 790, 860, 195, "StateEstimate", ["time_ms", "pos, vel, acc"], "entity")
    classbox(f, 40, 1005, 200, "Config", ["kv: map<key, val>"], "entity")
    classbox(f, 290, 1005, 240, "FrameReport", ["tracks: TrackReport[*]", "t_total_ms"], "entity")
    L = lambda pts, **k: f.line(pts, sw=1.3, **k)
    LS = 13
    # 数据源 ◆ 组帧器
    L([(40, 100), (16, 100), (16, 450), (40, 450)], tail="diamond", head="open")
    L([(40, 235), (16, 235)], tail="diamond", head="none")
    # 界面
    L([(370, 152), (370, 195)], tail="diamond", head="none")
    L([(475, 100), (487, 100), (487, 440), (475, 440)], head="open")
    f.text(493, 335, "信号/槽", LS, "start")
    L([(300, 400), (300, 335), (140, 335), (140, 276)], dash="6,4", head="open")
    f.text(220, 329, "«use»", LS)
    # 控制
    L([(475, 470), (500, 470)], head="open")
    L([(620, 400), (620, 131)], dash="6,4", head="open")
    f.text(628, 300, "观察者通知", LS, "start")
    L([(800, 173), (800, 375), (700, 375), (700, 400)], head="open")
    L([(720, 440), (765, 440)], tail="diamond", head="open")
    L([(782, 630), (782, 481)], head="triangle")
    L([(800, 550), (782, 550)], head="none")
    L([(800, 630), (782, 630)], head="none")
    L([(610, 544), (610, 600)], tail="diamond", head="open")
    L([(520, 544), (520, 572), (370, 572), (370, 600)], tail="diamond", head="open")
    L([(720, 650), (745, 650), (745, 730), (765, 730)], head="open")
    L([(892, 661), (892, 690)], head="open")
    # 创建 / 实体关系
    L([(200, 502), (200, 828), (360, 828), (360, 860)], dash="6,4", head="open")
    f.text(206, 760, "«create»", LS, "start")
    L([(290, 905), (240, 905)], tail="diamond", head="open")
    f.text(256, 897, "1..*", LS)
    L([(420, 681), (420, 840), (630, 840), (630, 860)], tail="diamond", head="open")
    f.text(658, 856, "0..*", LS)
    L([(740, 900), (790, 900)], tail="diamond", head="open")
    f.text(775, 892, "1", LS)
    return f.save(out, conv)


# ================================================================ 三、ERD
def fig_erd(out, conv):
    f = Fig(960, 500)
    entity(f, 20, 30, 200, "雷达站", ["PK 站号", "名称", "站址坐标"])
    entity(f, 360, 30, 220, "扫描帧", ["PK 帧号", "FK 站号", "开始时刻", "结束时刻"])
    entity(f, 720, 30, 220, "点迹", ["PK 点迹号", "FK 帧号", "时刻", "斜距 / 方位 / 俯仰", "径向速度 / 幅度"])
    entity(f, 20, 330, 200, "航迹", ["PK 航迹号", "起始时刻", "生命周期状态", "命中次数"])
    entity(f, 360, 330, 220, "航迹状态", ["PK 航迹号 + 时刻", "位置 / 速度 / 加速度", "输出来源", "降级状态",
                                         "FK 关联点迹号"])
    entity(f, 720, 330, 220, "录取报文", ["PK 文件名 + 序号", "到达时刻", "报文类别", "原始字节"])
    seg = lambda pts: f.line(pts, head="none", sw=1.3)
    lab = lambda x, y, t: f.text(x, y, t, S, bold=True)

    def hrel(xa, xb, y, name, ca, cb):
        cx = (xa + xb) / 2
        diamond(f, cx, y, 96, 50, name, S)
        seg([(xa, y), (cx - 48, y)])
        seg([(cx + 48, y), (xb, y)])
        lab(xa + 12, y - 8, ca)
        lab(xb - 12, y - 8, cb)
    hrel(220, 360, 80, "产生", "1", "N")
    hrel(580, 720, 80, "包含", "1", "N")
    hrel(220, 360, 380, "更新", "1", "N")
    # 点迹 —— 关联 —— 航迹状态
    diamond(f, 650, 262, 96, 50, "关联", S)
    seg([(770, 188), (770, 262), (698, 262)])
    seg([(602, 262), (470, 262), (470, 330)])
    lab(784, 212, "1")
    lab(496, 318, "0..1")
    # 点迹 —— 解码得到 —— 录取报文
    diamond(f, 870, 262, 96, 50, "解码\n得到", 14)
    seg([(870, 188), (870, 237)])
    seg([(870, 287), (870, 330)])
    lab(884, 212, "N")
    lab(884, 318, "1")
    return f.save(out, conv)


# ================================================================ 三、活动图：报文接收与组帧
def fig_actframe(out, conv):
    f = Fig(900, 910)
    cx = 450
    LS = S
    lab = lambda x, y, t, an="middle": f.text(x, y, t, LS, an)
    init_node(f, cx, 25)
    f.line([(cx, 36), (cx, 60)])
    diamond(f, cx, 75, 34, 30)                                   # M1 合并
    f.line([(cx, 90), (cx, 110)])
    act(f, 300, 110, 300, 50, "接收 UDP 报文")
    f.line([(cx, 160), (cx, 190)])
    diamond(f, cx, 205, 34, 30)                                  # D0
    act(f, 40, 180, 220, 50, "输出未闭合的帧", F - 1)
    f.line([(cx - 17, 205), (260, 205)])
    lab(346, 195, "[数据流结束]")
    final_node(f, 150, 290)
    f.line([(150, 230), (150, 276)])
    f.line([(cx, 220), (cx, 270)])
    lab(cx + 10, 250, "[收到报文]", "start")
    diamond(f, cx, 285, 34, 30)                                  # D1
    act(f, 640, 310, 220, 50, "写入录取文件", F - 1)
    f.line([(cx + 17, 285), (750, 285), (750, 310)])
    lab(600, 277, "[开启录取]")
    diamond(f, cx, 405, 34, 30)                                  # M2 合并
    f.line([(750, 360), (750, 405), (cx + 17, 405)])
    f.line([(cx, 300), (cx, 390)])
    lab(cx - 10, 352, "[未开启]", "end")
    act(f, 300, 440, 300, 50, "解码并校验数据块")
    f.line([(cx, 420), (cx, 440)])
    diamond(f, cx, 530, 34, 30)                                  # D2
    f.line([(cx, 490), (cx, 515)])
    act(f, 640, 505, 220, 50, "丢弃报文并计数", F - 1)
    f.line([(cx + 17, 530), (640, 530)])
    lab(553, 522, "[校验失败]")
    f.line([(860, 530), (885, 530), (885, 75), (cx + 17, 75)])
    diamond(f, cx, 615, 34, 30)                                  # D3
    f.line([(cx, 545), (cx, 600)])
    lab(cx - 10, 578, "[校验通过]", "end")
    act(f, 40, 587, 240, 56, "时间转换后\n加入当前帧缓存", F - 1)
    f.line([(cx - 17, 615), (280, 615)])
    lab(357, 607, "[点迹记录]")
    f.line([(40, 615), (15, 615), (15, 75), (cx - 17, 75)])
    diamond(f, cx, 705, 34, 30)                                  # D4
    f.line([(cx, 630), (cx, 690)])
    lab(cx + 10, 666, "[扇区 / 北向记录]", "start")
    f.line([(cx + 17, 705), (885, 705), (885, 530)], head="none")
    lab(640, 697, "[未满足组帧条件]")
    act(f, 300, 755, 300, 50, "闭合当前帧")
    f.line([(cx, 720), (cx, 755)])
    lab(cx + 10, 742, "[北向报文 / 满 N 个扇区]", "start")
    act(f, 300, 840, 300, 50, "提交跟踪处理")
    f.line([(cx, 805), (cx, 840)])
    f.line([(600, 865), (885, 865), (885, 705)], head="none")
    return f.save(out, conv)


# ================================================================ 三、时序图：单帧处理
def fig_seqframe(out, conv):
    f = Fig(1000, 760)
    xs = {"src": 65, "eng": 195, "asc": 330, "be": 465, "kf": 600, "fs": 730, "tm": 845, "obs": 948}
    names = {"src": "数据接入", "eng": "TrackerEngine", "asc": "IAssociator", "be": "IInference\nBackend",
             "kf": "KalmanFilter3D", "fs": "FilterStage", "tm": "Track\nManager", "obs": "Observer"}
    widths = {"src": 110, "eng": 130, "asc": 120, "be": 120, "kf": 130, "fs": 110, "tm": 96, "obs": 88}
    for k, x in xs.items():
        lifeline(f, x, 15, 745, names[k], widths[k], 14)
    for k, a, b in [("eng", 85, 730), ("asc", 160, 380), ("be", 255, 292), ("be", 570, 605), ("kf", 430, 458),
                    ("fs", 490, 650), ("tm", 676, 698), ("obs", 712, 730)]:
        f.activation(xs[k], a, b)
    msg(f, xs["src"], xs["eng"] - 6, 90, "1:提交扫描帧")
    msg(f, xs["eng"], xs["eng"], 108, "2:预处理")
    msg(f, xs["eng"] + 6, xs["asc"] - 6, 165, "3:associate()")
    msg(f, xs["asc"], xs["asc"], 182, "3.1:波门筛选")
    frag(f, 280, 212, 245, 96, "alt [AI 关联]")
    msg(f, xs["asc"] + 6, xs["be"] - 6, 260, "3.2:run()")
    msg(f, xs["be"] - 6, xs["asc"] + 6, 290, "得分", ret=True)
    msg(f, xs["asc"], xs["asc"], 325, "3.3:求解指派")
    msg(f, xs["asc"] - 6, xs["eng"] + 6, 378, "关联结果", ret=True)
    frag(f, 150, 398, 510, 72, "loop [已关联航迹]")
    msg(f, xs["eng"] + 6, xs["kf"] - 6, 440, "4:predict(); update()")
    msg(f, xs["eng"] + 6, xs["fs"] - 6, 495, "5:estimate()")
    msg(f, xs["fs"], xs["fs"], 512, "5.1:动态拼批")
    msg(f, xs["fs"] - 6, xs["be"] + 6, 575, "5.2:run()")
    msg(f, xs["be"] + 6, xs["fs"] - 6, 602, "输出状态", ret=True)
    msg(f, xs["fs"], xs["fs"], 618, "5.3:降级检查")
    msg(f, xs["eng"] + 6, xs["tm"] - 6, 680, "6:起始/更新航迹")
    msg(f, xs["eng"] + 6, xs["obs"] - 6, 716, "7:onFrame(report)")
    return f.save(out, conv)


# ================================================================ 三、活动图：点迹关联
def fig_actassoc(out, conv):
    f = Fig(880, 900)
    cx = 380
    init_node(f, cx, 22)
    steps = [(60, "各航迹一步预测（KF）"), (140, "三级波门筛选候选点迹"), (220, "保留 Top-K 候选")]
    f.line([(cx, 33), (cx, 60)])
    for i, (y, s) in enumerate(steps):
        act(f, cx - 170, y, 340, 50, s)
        if i < len(steps) - 1:
            f.line([(cx, y + 50), (cx, steps[i + 1][0])])
    diamond(f, cx, 315, 34, 30)
    f.line([(cx, 270), (cx, 300)])
    act(f, cx - 170, 360, 340, 50, "组织输入张量")
    f.line([(cx, 330), (cx, 360)], label="[AI 策略]", lpos=0.5, loff=(-46, 4), lsize=S)
    act(f, cx - 170, 440, 340, 50, "关联模型推理")
    f.line([(cx, 410), (cx, 440)])
    diamond(f, cx, 530, 34, 30)
    f.line([(cx, 490), (cx, 515)])
    act(f, cx - 170, 575, 340, 56, "得分转换为概率代价\n（含“无匹配”代价）", F - 1)
    f.line([(cx, 545), (cx, 575)], label="[推理成功]", lpos=0.5, loff=(-50, 4), lsize=S)
    act(f, 600, 440, 260, 56, "以马氏距离为代价\n（GNN）", F - 1)
    f.line([(cx + 17, 315), (730, 315), (730, 440)])
    f.text(480, 307, "[GNN 策略]", S)
    f.line([(cx + 17, 530), (560, 530), (560, 468), (600, 468)])
    f.text(475, 552, "[推理失败 / 超时]", S)
    diamond(f, cx, 665, 34, 30)
    f.line([(cx, 631), (cx, 650)])
    f.line([(730, 496), (730, 665), (cx + 17, 665)])
    act(f, cx - 170, 705, 340, 50, "构造增广代价矩阵")
    f.line([(cx, 680), (cx, 705)])
    act(f, cx - 170, 785, 340, 50, "求解全局最优指派")
    f.line([(cx, 755), (cx, 785)])
    final_node(f, cx, 870)
    f.line([(cx, 835), (cx, 856)])
    f.crop = (190, 0, 690, 900)
    return f.save(out, conv)


# ================================================================ 三、状态图
def fig_lifecycle(out, conv):
    f = Fig(940, 440)
    init_node(f, 40, 200)
    f.text(40, 236, "未关联点迹", S)
    state(f, 90, 150, 190, 100, "暂态", "M/N 起始考察\n不对外上报")
    state(f, 400, 30, 190, 100, "确认", "正常关联更新")
    state(f, 400, 270, 190, 100, "外推", "预测外推维持")
    state(f, 720, 150, 170, 100, "撤销", "释放历史滑窗", fill="#EEEEEE")
    f.line([(51, 200), (90, 200)])
    f.line([(280, 180), (400, 90)], label="[N 帧内命中 ≥ M]", lpos=0.45, loff=(-60, -12), lsize=S)
    f.line([(465, 130), (465, 270)], label="漏检", lpos=0.5, loff=(-24, 4), lsize=S)
    f.line([(525, 270), (525, 130)], label="重新关联", lpos=0.5, loff=(40, 4), lsize=S)
    f.line([(590, 55), (630, 55), (630, 105), (590, 105)], label="关联成功", lpos=0.5, loff=(40, 4), lsize=S)
    f.line([(590, 320), (720, 225)], label="[连续漏检 > 门限]", lpos=0.5, loff=(70, 22), lsize=S)
    f.line([(185, 250), (185, 415), (805, 415), (805, 250)], label="[N 帧内命中 < M]", lpos=0.5, loff=(0, -8), lsize=S)
    final_node(f, 920, 200)
    f.line([(890, 200), (906, 200)])
    return f.save(out, conv)


def fig_guard(out, conv):
    f = Fig(940, 470)
    init_node(f, 35, 235)
    state(f, 80, 175, 200, 120, "冷启动", "输出 KF 结果\n历史帧数不足")
    state(f, 470, 30, 230, 120, "生效", "输出 AI 与 KF\n加权融合结果")
    state(f, 470, 320, 230, 120, "降级", "输出 KF 结果\n统计连续健康帧")
    f.line([(46, 235), (80, 235)])
    f.line([(280, 205), (470, 95)], label="[帧数足够且检查通过]", lpos=0.4, loff=(-70, -14), lsize=S)
    f.line([(280, 265), (470, 380)], label="[检查失败]", lpos=0.45, loff=(-40, 26), lsize=S)
    f.line([(555, 150), (555, 320)], label="[任一检查失败]", lpos=0.45, loff=(-62, 4), lsize=S)
    f.line([(620, 320), (620, 150)], label="[连续健康 ≥ 门限]", lpos=0.55, loff=(72, 4), lsize=S)
    f.line([(700, 60), (740, 60), (740, 115), (700, 115)], label="[检查通过]", lpos=0.5, loff=(44, 4), lsize=S)
    f.note(760, 170, 170, 124, "检查项：\n有限数值\n偏离量测\n速度/加速度范围\n状态跳变\n推理超时", 14)
    return f.save(out, conv)


# ================================================================ 三、时序图：插件调用 / 热更新
def fig_seqplugin(out, conv):
    f = Fig(960, 560)
    xs = [90, 290, 480, 660, 850]
    names = ["宿主\n适配层", "C 接口\nait_filter_window", "FeatureBuilder", "IInferenceBackend", "降级检查"]
    for x, n in zip(xs, names):
        lifeline(f, x, 15, 545, n, 160 if "\n" in n else 150, 14)
    f.activation(xs[0], 80, 462)
    f.activation(xs[1], 136, 455)
    f.activation(xs[2], 165, 200)
    f.activation(xs[3], 245, 282)
    f.activation(xs[4], 365, 400)
    msg(f, xs[0], xs[0], 88, "1:取最近 n 帧量测")
    msg(f, xs[0] + 6, xs[1] - 6, 140, "2:ait_filter_window(window)")
    msg(f, xs[1] + 6, xs[2] - 6, 170, "3:build(window)")
    msg(f, xs[2] - 6, xs[1] + 6, 198, "输入张量", ret=True)
    msg(f, xs[1] + 6, xs[3] - 6, 250, "4:run(tensors)")
    msg(f, xs[3] - 6, xs[1] + 6, 280, "模型输出", ret=True)
    msg(f, xs[1], xs[1], 310, "5:解码为状态")
    msg(f, xs[1] + 6, xs[4] - 6, 370, "6:checkAiOutput(state)")
    msg(f, xs[4] - 6, xs[1] + 6, 398, "检查结论", ret=True)
    msg(f, xs[1] - 6, xs[0] + 6, 452, "7:返回状态与 ai_ok", ret=True)
    frag(f, 20, 475, 360, 60, "alt [ai_ok = 1]")
    f.text(40, 520, "适配层写回 AI 状态；否则保留 KF 结果", 14, "start")
    return f.save(out, conv)


def fig_seqhot(out, conv):
    f = Fig(960, 560)
    xs = {"u": 85, "mw": 260, "ew": 455, "eng": 660, "cmp": 860}
    names = {"u": "调试人员", "mw": "MainWindow\n（界面线程）", "ew": "EngineWorker\n（工作线程）", "eng": "TrackerEngine",
             "cmp": "关联 / 滤波 /\n航迹管理"}
    for k, x in xs.items():
        lifeline(f, x, 15, 545, names[k], 150, 14)
    f.activation(xs["mw"], 88, 140)
    f.activation(xs["ew"], 132, 330)
    f.activation(xs["eng"], 200, 300)
    f.activation(xs["cmp"], 230, 262)
    msg(f, xs["u"], xs["mw"] - 6, 92, "1:修改参数/切换策略")
    msg(f, xs["mw"] + 6, xs["ew"] - 6, 136, "2:requestParam()")
    msg(f, xs["ew"], xs["ew"], 155, "3:等待当前帧结束")
    msg(f, xs["ew"] + 6, xs["eng"] - 6, 206, "4:updateParams()")
    msg(f, xs["eng"] + 6, xs["cmp"] - 6, 234, "5:applyConfig()")
    msg(f, xs["eng"] - 6, xs["ew"] + 6, 298, "完成", ret=True)
    msg(f, xs["ew"] - 6, xs["mw"] + 6, 328, "6:statusText()", ret=True)
    frag(f, 200, 362, 520, 128, "loop [后续每一帧]")
    f.activation(xs["ew"], 395, 470)
    f.activation(xs["eng"], 400, 435)
    msg(f, xs["ew"] + 6, xs["eng"] - 6, 405, "7:process(frame)")
    msg(f, xs["eng"] - 6, xs["ew"] + 6, 433, "FrameReport", ret=True)
    msg(f, xs["ew"] - 6, xs["mw"] + 6, 466, "8:frameReady()", ret=True)
    f.activation(xs["mw"], 470, 520)
    msg(f, xs["mw"] - 6, xs["u"], 515, "9:刷新态势与统计", ret=True)
    return f.save(out, conv)


# ================================================================ 三、界面原型
def fig_gui(out, conv):
    import random
    f = Fig(960, 620)
    f.rect(10, 10, 940, 600, "#FFFFFF", "#000", 1.5, 6)
    f.rect(10, 10, 940, 32, "#E6E6E6", "#000", 1.2, 6)
    f.text(480, 32, "AITrack 智能跟踪显控与调试平台", S)
    f.rect(10, 42, 940, 40, "#F5F5F5", "#000", 1, 0)
    x = 18
    for s in ["打开录取", "实时接入", "加载仿真", "▶ 播放", "⏸ 暂停", "⏭ 单步", "AI关联 ▾", "AI+KF ▾"]:
        w = max(70, len(s) * 15 + 18)
        f.rect(x, 49, w, 26, "#FFFFFF", "#666", 1, 4)
        f.text(x + w / 2, 67, s, 14)
        x += w + 8
    f.rect(18, 90, 640, 380, "#FFFFFF", "#000", 1, 0)
    for r in (45, 90, 135, 180):
        f.circle(338, 280, r, fill="none", stroke="#BBBBBB", sw=1)
    f.circle(338, 280, 3, fill="#000", stroke="#000")
    rnd = random.Random(3)
    for _ in range(22):
        f.circle(rnd.uniform(60, 620), rnd.uniform(115, 450), 2, fill="#888888", stroke="#888888", sw=0.5)
    for (x0, y0), (x1, y1), mk, tid in [((130, 400), (250, 240), "sq", "3"), ((500, 440), (430, 200), "sq", "5"),
                                         ((580, 150), (420, 140), "tri", "8"), ((180, 150), (260, 175), "ci", "12")]:
        f.line([(x0, y0), (x1, y1)], sw=1.3, head="none", dash="4,3" if mk == "ci" else None)
        if mk == "sq":
            f.rect(x1 - 6, y1 - 6, 12, 12, "#FFFFFF", "#000", 1.5, 0)
        elif mk == "tri":
            f.polygon([(x1, y1 - 8), (x1 + 7, y1 + 6), (x1 - 7, y1 + 6)], fill="#FFFFFF", stroke="#000", sw=1.5)
        else:
            f.circle(x1, y1, 6, fill="#FFFFFF", stroke="#000", sw=1.5)
        f.text(x1 + 12, y1 - 8, tid, 14, "start")
    f.text(26, 110, "帧 86  航迹 6  单帧 0.42 ms", 14, "start")
    f.text(26, 462, "□ 融合  △ 降级  ○ 外推  · 点迹", 14, "start")
    f.rect(668, 90, 274, 380, "#FAFAFA", "#000", 1, 0)
    f.text(805, 114, "系统参数（热更新）", S, bold=True)
    for i, (k, v) in enumerate([("上下文窗口", "30"), ("融合权重 α", "0.70"), ("降级偏离门限", "60"), ("恢复健康帧", "3"),
                                ("关联波门 χ²", "16.27"), ("候选点迹数 K", "8"), ("起始 M/N", "3/4"), ("最大外推帧", "5"),
                                ("过程噪声 q", "5.0")]):
        y = 132 + i * 36
        f.text(680, y + 18, k, 14, "start")
        f.rect(850, y + 2, 80, 24, "#FFFFFF", "#888", 1, 3)
        f.text(890, y + 19, v, 14)
    f.rect(18, 478, 924, 100, "#FAFAFA", "#000", 1, 0)
    hdr = ["ID", "状态", "来源", "X(m)", "Y(m)", "速度(m/s)"]
    rows = [["3", "确认", "融合", "-8215", "31840", "252"], ["8", "确认", "降级", "4121", "35121", "307"]]
    cw = 924 / len(hdr)
    for j, s in enumerate(hdr):
        f.rect(18 + j * cw, 482, cw, 26, "#EEEEEE", "#999", 0.8, 0)
        f.text(18 + j * cw + cw / 2, 500, s, 14)
    for i, r in enumerate(rows):
        for j, s in enumerate(r):
            f.rect(18 + j * cw, 508 + i * 30, cw, 30, "#FFFFFF", "#CCCCCC", 0.8, 0)
            f.text(18 + j * cw + cw / 2, 528 + i * 30, s, 14)
    f.rect(10, 582, 940, 28, "#F0F0F0", "#000", 1, 0)
    f.text(940, 601, "接收报文 2042 ｜ 错误 0 ｜ 关联 0.08 ms ｜ 滤波 0.21 ms ｜ 降级 3", 14, "end")
    return f.save(out, conv)


# ================================================================ 三、技术路线
def fig_roadmap(out, conv):
    f = Fig(960, 800)
    f.text(100, 34, "已有资产 / 输入", T, bold=True)
    f.text(480, 34, "研究与开发过程", T, bold=True)
    f.text(860, 34, "阶段成果", T, bold=True)
    phases = [("需求分析", ["典型系统与\n数据流调研", "报文与模型\n接口梳理", "UML 用例\n与需求规格"]),
              ("总体设计", ["分层与插件化\n架构", "报文协议与\n数据设计", "组件划分与\n接口定义"]),
              ("数据接入", ["报文接收\n与编解码", "扫描组帧", "录取与回放"]),
              ("跟踪处理", ["点迹关联\nGNN / AI", "状态估计与\n运行时降级", "航迹管理\n与分发"]),
              ("显控评测", ["态势显控", "参数热更新\n与策略切换", "仿真与评测"]),
              ("集成测试", ["单元 / 集成\n测试", "对比实验", "插件集成"])]
    ys = [56 + i * 122 for i in range(6)]
    for (title, subs), y in zip(phases, ys):
        f.rect(215, y, 530, 100, "#FFFFFF", "#000", 1.4, 8)
        f.box(225, y + 12, 100, 76, title, DARK, F)
        for k, s in enumerate(subs):
            f.box(337 + k * 135, y + 12, 125, 76, s, WHITE, S)
    for i in range(5):
        f.line([(480, ys[i] + 100), (480, ys[i + 1])], sw=1.6)
    for y, h, s in [(56, 222, "雷达数据处理理论\nASTERIX 标准\n典型跟踪系统流程"), (300, 100, "开源实现\nStone Soup、asterix\nONNX Runtime、Qt"),
                    (422, 100, "智能跟踪模型\n（ONNX 文件）"), (544, 222, "仿真场景\n+ 录取数据")]:
        f.box(10, y, 180, h, s, GRAY, S)
        f.line([(190, y + h / 2), (215, y + h / 2)])
    for y, s in zip(ys, ["需求分析报告", "概要设计报告", "数据接入\n子系统", "跟踪处理与\n推理子系统", "显控与评测\n子系统",
                         "测试报告\n学位论文"]):
        f.box(770, y + 12, 180, 76, s, GRAY, S)
        f.line([(745, y + 50), (770, y + 50)])
    return f.save(out, conv)


FIGS = [("fig01_platform.png", fig_platform), ("fig02_context.png", fig_context), ("fig03_ucdata.png", fig_ucdata),
        ("fig04_uctrack.png", fig_uctrack), ("fig05_ucout.png", fig_ucout), ("fig06_ucdisplay.png", fig_ucdisplay),
        ("fig07_arch.png", fig_arch), ("fig08_package.png", fig_package), ("fig09_component.png", fig_component),
        ("fig10_deploy.png", fig_deploy), ("fig11_class.png", fig_class), ("fig12_erd.png", fig_erd),
        ("fig13_actframe.png", fig_actframe), ("fig14_seqframe.png", fig_seqframe), ("fig15_actassoc.png", fig_actassoc),
        ("fig16_lifecycle.png", fig_lifecycle), ("fig17_guard.png", fig_guard), ("fig18_seqplugin.png", fig_seqplugin),
        ("fig19_seqhot.png", fig_seqhot), ("fig20_gui.png", fig_gui), ("fig21_roadmap.png", fig_roadmap)]

if __name__ == "__main__":
    conv, outdir = sys.argv[1], sys.argv[2]
    only = sys.argv[3:]
    for name, fn in FIGS:
        if only and not any(o in name for o in only):
            continue
        fn(os.path.join(outdir, name), conv)
        print("ok", name)
