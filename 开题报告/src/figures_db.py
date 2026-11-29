# -*- coding: utf-8 -*-
"""figures_db.py —— “含数据库设计”版本需要改动的插图（SQLite 数据存储）。
其余插图与基础版共用 figures.py。
运行：python3 figures_db.py <svg2png 可执行文件> <输出目录> [只渲染的关键字...]"""
import os
import sys

import figures as B
from figures import (Fig, GRAY, WHITE, DARK, T, F, S, M, diamond, package, component, assembly, node3d, artifact,
                     entity, classbox, ucase, uc_frame, assoc_line, incl)


# ---------------------------------------------------------------- 用例图：显控调试、评测与数据管理
def fig_ucdisplaydb(out, conv):
    f = Fig(960, 520)
    uc_frame(f, 190, 10, 580, 500, "显控调试与评测")
    left = [(370, 85, "显示目标态势"), (370, 157, "查看航迹详情"), (370, 229, "调整系统参数"), (370, 301, "切换处理策略"),
            (370, 373, "查看运行日志"), (370, 445, "管理录取文件")]
    right = [(625, 200, "运行仿真场景"), (625, 275, "执行对比评测"), (625, 350, "导出评测结果"), (625, 425, "查询历史数据")]
    for x, y, s in left + right:
        ucase(f, x, y, s, rx=112, ry=27)
    f.actor(75, 200, "调试人员")
    f.actor(880, 250, "评测人员")
    for _, y, _ in left:
        assoc_line(f, (100, 235), (258, y))
    for _, y, _ in right:
        assoc_line(f, (855, 285), (737, y))
    incl(f, (625, 173), (450, 104), text="«include»", lpos=0.5, loff=(30, -6))
    return f.save(out, conv)


# ---------------------------------------------------------------- 架构图：数据接入/输出层增加数据存储
def fig_archdb(out, conv):
    f = Fig(960, 700)
    f.box(20, 10, 920, 46, "外部系统：雷达点迹录取设备 ｜ 显控终端 ｜ 指挥 / 上级融合系统 ｜ 宿主跟踪软件", GRAY, S)
    bands = [("应用与\n交互层", ["显控调试界面", "跟踪服务程序", "仿真与评测工具", "宿主插件接口"]),
             ("核心跟踪\n引擎层", ["流水线主控", "点迹-航迹关联\nGNN ｜ AI", "状态估计\nKF ｜ AI ｜ AI+KF", "航迹管理"]),
             ("智能推理\n服务层", ["模型管理", "批量推理", "运行时降级", "ONNX Runtime\n后端适配"]),
             ("预处理层", ["极坐标转换", "点迹质检", "航迹历史滑窗", "模型输入构造"]),
             ("数据接入/\n输出层", ["报文接收与\n编解码、组帧", "录取与回放", "航迹分发与导出", "数据存储\n（SQLite）"])]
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


# ---------------------------------------------------------------- 包图：增加 storage 包
def fig_packagedb(out, conv):
    f = Fig(960, 680)
    P = {
        "app": (30, 50, 260, 100, "app 应用层", ["gui 显控调试界面", "apps 跟踪服务 / 工具"]),
        "host": (360, 50, 240, 100, "host 插件接口", ["c_api 稳定 C 接口"]),
        "eval": (670, 50, 260, 100, "eval 仿真评测", ["simulator 场景仿真", "metrics 评测指标"]),
        "io": (30, 240, 260, 124, "io 数据接入/输出", ["protocol 报文协议", "record 录取回放", "io UDP 收发 / 导出"]),
        "core": (360, 240, 240, 124, "core 跟踪引擎", ["engine 流水线主控", "association 关联", "filtering 状态估计"]),
        "track": (670, 240, 260, 100, "track 航迹管理", ["track 航迹实体", "track_manager 生命周期"]),
        "infer": (30, 440, 260, 100, "infer 智能推理", ["inference 后端抽象", "ort_backend ONNX 后端"]),
        "pre": (360, 440, 240, 100, "preprocess 预处理", ["coord 坐标转换", "feature 输入构造"]),
        "storage": (670, 440, 260, 100, "storage 数据存储", ["track_store 存储接口", "sqlite_store SQLite 实现"]),
    }
    for k, (x, y, w, h, n, it) in P.items():
        package(f, x, y, w, h, n, it)
    package(f, 30, 610, 900, 46, "common 公共基础", ["config 配置 · log 日志 · linalg 矩阵运算（被其他各包共用）"])
    dep = lambda a, b: f.line([a, b], dash="6,4", sw=1.3, head="open")
    dep((160, 150), (160, 214))          # app -> io
    dep((290, 110), (360, 300))          # app -> core
    dep((480, 150), (480, 214))          # host -> core
    dep((670, 110), (600, 280))          # eval -> core
    dep((600, 300), (670, 300))          # core -> track
    dep((420, 364), (180, 414))          # core -> infer
    dep((480, 364), (480, 414))          # core -> pre
    dep((290, 300), (360, 320))          # io -> core (Frame)
    dep((670, 470), (600, 345))          # storage -> core（FrameReport）
    f.line([(930, 110), (945, 110)], dash="6,4", sw=1.3, head="none")
    f.line([(945, 110), (945, 470), (930, 470)], dash="6,4", sw=1.3, head="open")   # eval -> storage
    f.text(480, 590, "注：虚线箭头表示 «use» 依赖；app 也通过 storage 的存储接口查询历史数据，图中省略", 13)
    return f.save(out, conv)


# ---------------------------------------------------------------- 组件图：增加数据存储组件
def fig_componentdb(out, conv):
    f = Fig(1000, 610)
    component(f, 330, 20, 300, 90, "应用控制组件\n（跟踪服务 / 显控工作线程）", F - 1)
    component(f, 730, 20, 210, 90, "插件接口组件", F)
    component(f, 20, 240, 250, 90, "报文接入组件", F)
    component(f, 375, 240, 230, 90, "跟踪引擎组件", F)
    component(f, 750, 240, 230, 90, "航迹分发组件", F)
    component(f, 20, 450, 250, 90, "仿真评测组件", F)
    component(f, 330, 450, 200, 90, "智能推理组件", F)
    component(f, 750, 450, 230, 90, "数据存储组件\n（SQLite）", F - 1)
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
    assembly(f, (490, 450), (490, 330), "IInferenceBackend", loff=(-16, 44), anchor="end")
    seg([(750, 495), (575, 495)])
    assembly(f, (575, 495), (575, 330), "IEngineObserver", loff=(14, 5), anchor="start")
    seg([(865, 540), (865, 575)])
    assembly(f, (865, 575), (145, 575), "ITrackStore", loff=(0, -20))
    seg([(145, 575), (145, 540)])
    f.line([(940, 65), (962, 65)], head="none", sw=1.4)
    f.circle(971, 65, 9, fill="#fff", stroke="#000", sw=1.4)
    f.text(970, 98, "C 接口", S)
    return f.save(out, conv)


# ---------------------------------------------------------------- 部署图：增加 aitrack.db
def fig_deploydb(out, conv):
    f = Fig(960, 650)
    node3d(f, 20, 60, 230, 220, "雷达站")
    artifact(f, 40, 110, 190, 60, "点迹录取设备", S)
    artifact(f, 40, 190, 190, 60, "aitrack_replay\n（测试时替代）", S)
    node3d(f, 300, 60, 340, 560, "跟踪服务器")
    artifact(f, 320, 110, 300, 60, "aitrack_run\n跟踪服务进程", S)
    artifact(f, 320, 195, 300, 60, "aitrack_core 核心库\n（含 SQLite 存储）", S)
    artifact(f, 320, 280, 140, 60, "onnxruntime", S)
    artifact(f, 480, 280, 140, 60, "models/*.onnx", S)
    artifact(f, 320, 365, 140, 60, "aitrack.ini\n配置文件", S)
    artifact(f, 480, 365, 140, 60, "*.rec\n录取文件", S)
    artifact(f, 320, 450, 300, 60, "aitrack.db（SQLite 数据库文件）", S)
    artifact(f, 320, 535, 300, 60, "aitrack_gui 显控调试界面", S)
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


# ---------------------------------------------------------------- 类图：在基础版上增加存储接口与实现
def fig_classdb(out, conv):
    orig_save = Fig.save

    def save_with_store(self, path, svg2png, scale=2.0):
        classbox(self, 560, 1005, 205, "ITrackStore", ["+saveFrame(report)", "+query(cond)"], "interface")
        classbox(self, 800, 1005, 185, "SqliteTrackStore", [])
        self.line([(800, 1035), (765, 1035)], sw=1.3, head="triangle")
        self.line([(560, 1056), (530, 1056)], sw=1.3, dash="6,4", head="open")
        return orig_save(self, path, svg2png, scale)
    Fig.save = save_with_store
    try:
        return B.fig_class(out, conv)
    finally:
        Fig.save = orig_save


# ---------------------------------------------------------------- 数据库 E-R 图
def fig_erddb(out, conv):
    f = Fig(1000, 800)
    C1, C2, C3 = (20, 210), (390, 230), (760, 220)
    E = {}

    def ent(key, col, y, name, attrs):
        E[key] = entity(f, col[0], y, col[1], name, attrs)
    ent("site", C1, 30, "雷达站", ["PK 站号", "名称", "经度 / 纬度 / 高度"])
    ent("file", C2, 30, "录取文件", ["PK 文件编号", "FK 站号", "文件路径", "起止时间", "报文数"])
    ent("frame", C1, 300, "帧统计", ["PK 会话编号 + 帧号", "时刻", "点迹数 / 航迹数", "处理时延", "降级次数"])
    ent("sess", C2, 300, "运行会话", ["PK 会话编号", "FK 文件编号", "数据来源", "起止时间", "关联 / 滤波策略", "参数快照"])
    ent("param", C3, 300, "参数变更", ["PK 变更编号", "FK 会话编号", "时刻", "参数名", "原值 / 新值"])
    ent("eval", C1, 600, "评测结果", ["PK 评测编号", "FK 会话编号", "场景 / 随机种子", "指标名", "指标值"])
    ent("track", C2, 600, "航迹", ["PK 航迹编号", "FK 会话编号", "批号", "起止时间", "终止状态", "命中次数"])
    ent("state", C3, 600, "航迹状态", ["PK 状态编号", "FK 航迹编号", "时刻", "位置 / 速度 / 加速度", "输出来源 / 降级状态",
                                     "关联点迹号"])
    seg = lambda pts: f.line(pts, head="none", sw=1.3)
    lab = lambda x, y, t: f.text(x, y, t, S, bold=True)

    def hrel(xa, xb, y, name, ca, cb):
        cx = (xa + xb) / 2
        diamond(f, cx, y, 96, 50, name, S)
        seg([(xa, y), (cx - 48, y)])
        seg([(cx + 48, y), (xb, y)])
        lab(xa + 14, y - 8, ca)
        lab(xb - 14, y - 8, cb)

    def vrel(x, ya, yb, name, ca, cb):
        cy = (ya + yb) / 2
        diamond(f, x, cy, 96, 50, name, S)
        seg([(x, ya), (x, cy - 25)])
        seg([(x, cy + 25), (x, yb)])
        lab(x + 18, ya + 20, ca)
        lab(x + 18, yb - 8, cb)
    hrel(230, 390, 80, "录取", "1", "N")
    vrel(505, E["file"][1] + E["file"][3], 300, "回放", "0..1", "N")
    hrel(230, 390, 360, "统计", "N", "1")
    hrel(620, 760, 360, "记录", "1", "N")
    vrel(505, E["sess"][1] + E["sess"][3], 600, "产生", "1", "N")
    hrel(620, 760, 650, "更新", "1", "N")
    # 运行会话 —— 评测 —— 评测结果（经两列之间的通道）
    ys = E["sess"][1] + E["sess"][3] - 20
    diamond(f, 310, 545, 96, 50, "评测", S)
    seg([(390, ys), (310, ys), (310, 520)])
    seg([(310, 570), (310, 650), (230, 650)])
    lab(372, ys - 8, "1")
    lab(244, 642, "N")
    return f.save(out, conv)


FIGS_DB = [("fig06_ucdisplaydb.png", fig_ucdisplaydb), ("fig07_archdb.png", fig_archdb),
           ("fig08_packagedb.png", fig_packagedb), ("fig09_componentdb.png", fig_componentdb),
           ("fig10_deploydb.png", fig_deploydb), ("fig11_classdb.png", fig_classdb), ("fig12_erddb.png", fig_erddb)]

if __name__ == "__main__":
    conv, outdir = sys.argv[1], sys.argv[2]
    only = sys.argv[3:]
    for name, fn in FIGS_DB:
        if only and not any(o in name for o in only):
            continue
        fn(os.path.join(outdir, name), conv)
        print("ok", name)
