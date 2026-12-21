# -*- coding: utf-8 -*-
"""消防应急照明与疏散指示系统产品综述 —— 三张矢量示意图

图序严格按正文出现顺序：
  图1 arch-system       系统架构（四层构成 + 两条供电路径 + 火灾联动改向）（1.5）
  图2 response-timeline 响应时间链 + 三档持续时间 + EPS 3 倍律（3.4）
  图3 scene-topology    六类场景共用骨架（五）

配色、坐标系用法沿用成熟模板（见 content-factory §7.3）：
  - newfig() 把整幅画布当成一个 axes（数据坐标 0~W, 0~H），隐藏刻度与轴线；
  - 所有元素都用同一套数据坐标，绝不混用 add_axes 的图幅比例坐标；
  - 全局字体 Microsoft YaHei；戒用 ↔ / ✓ / ≪ / ₂ / ℃ 等微软雅黑无字形字符。

Python 教学要点：
  - os.path.dirname(os.path.abspath(__file__))：脚本所在目录，用 __file__ 而非裸相对路径，
    保证从任意工作目录运行都能正确落盘。
  - matplotlib.use("Agg")：无界面后端，必须在 import pyplot 之前调用。
  - FancyBboxPatch / FancyArrowPatch：画圆角框与带箭头连线。
  - zip(layers, ys)：把「数据 + 坐标」两个等长列表逐项配对，常用于循环布局。
"""
import os
import matplotlib
matplotlib.use("Agg")  # 必须在 import pyplot 之前设置后端
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False

OUT = os.path.dirname(os.path.abspath(__file__))
W, H = 13.2, 8.6

# ---- light 主题配色（浅底深字）----
BG = "#FFFFFF"
INK = "#1F2933"
MUTED = "#5A6570"
GRID = "#E3E8EE"
C1 = "#1F6FEB"   # 主蓝（控制 / 供电）
C2 = "#0E9F6E"   # 绿（合规 / 照度达标）
C3 = "#E8833A"   # 橙（时间窗 / 权衡）
C4 = "#C2410C"   # 深橙（火灾 / 联动）
C5 = "#7C3AED"   # 紫（控制器 / 中枢）
CGREY = "#CBD2D9"


def newfig():
    """整幅画布当成一个坐标轴：数据坐标 0~W / 0~H，隐藏刻度与轴线。"""
    fig = plt.figure(figsize=(W / 1.32, H / 1.32), dpi=140, facecolor=BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")
    return fig, ax


def box(ax, x, y, w, h, fc, ec, lw=1.4, r=0.18, alpha=1.0, ls="-"):
    p = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                       linewidth=lw, edgecolor=ec, facecolor=fc,
                       alpha=alpha, linestyle=ls, zorder=2)
    ax.add_patch(p)
    return p


def txt(ax, x, y, s, size=9.4, color=INK, weight="normal",
        ha="center", va="center", zorder=6, rotation=0):
    ax.text(x, y, s, fontsize=size, color=color, weight=weight,
            ha=ha, va=va, zorder=zorder, fontfamily="Microsoft YaHei",
            rotation=rotation)


def arrow(ax, x1, y1, x2, y2, color=C1, lw=1.5, style="-|>"):
    p = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style,
                        mutation_scale=13, linewidth=lw, color=color,
                        connectionstyle="arc3,rad=0", zorder=5)
    ax.add_patch(p)
    return p


def header(ax, t, sub=None):
    """图标题 + 副标题。顶边控制在 ~7.6 以内，避免与其他元素冲突。"""
    txt(ax, W / 2, H - 0.52, t, size=14.0, weight="bold", ha="center")
    if sub:
        txt(ax, W / 2, H - 1.08, sub, size=9.2, color=MUTED, ha="center")


def footer(ax, s):
    """底部图注来源条。放在 y=0.32，主体内容不低于 0.75。"""
    ax.plot([0.4, W - 0.4], [0.72, 0.72], color=GRID, lw=1.0, zorder=1)
    txt(ax, 0.4, 0.35, s, size=8.0, color=MUTED, ha="left", va="center")


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, facecolor=BG, dpi=140)
    plt.close(fig)
    print("saved:", path)


# ============================================================
# 图1：系统架构 —— 四层构成 + 两条供电路径 + 火灾联动改向
# ============================================================
def fig_arch():
    fig, ax = newfig()
    header(ax, "图1  消防应急照明与疏散指示系统架构",
           "控制层 / 供电层 / 终端层三层构成，两条供电路径，火灾联动改向链路")

    # 左侧：火灾报警联动输入（上）与图形显示（下）
    box(ax, 0.30, 6.05, 1.85, 1.15, "#FFF7ED", C4, lw=1.6)
    txt(ax, 1.22, 6.85, "火灾自动报警", size=9.6, weight="bold", color=C4)
    txt(ax, 1.22, 6.50, "探测器 / 手报", size=8.2, color=INK)
    txt(ax, 1.22, 6.27, "防火分区定位", size=8.0, color=MUTED)
    box(ax, 0.30, 4.55, 1.85, 1.15, "#F0FDF6", C2, lw=1.6)
    txt(ax, 1.22, 5.35, "图形显示装置", size=9.6, weight="bold", color=C2)
    txt(ax, 1.22, 5.00, "消防控制室", size=8.2, color=INK)
    txt(ax, 1.22, 4.77, "状态 / 故障可视", size=8.0, color=MUTED)

    # 中部：三层架构（自上而下）
    layers = [
        ("① 控制层", "应急照明控制器：预置疏散方案、接收联动、动态改向、故障记录", C5, "#F5F3FF"),
        ("② 供电层", "集中电源 / 应急照明配电箱：主备电转换、回路分配、容量管理", C1, "#EFF6FF"),
        ("③ 终端层", "照明灯（持续/非持续）+ 标志灯（出口/方向/楼层/复合）", C2, "#F0FDF6"),
    ]
    lx, lw = 2.55, 6.25
    ys = [6.05, 4.55, 3.05]
    for (name, desc, ec, fc), y in zip(layers, ys):
        box(ax, lx, y, lw, 1.15, fc, ec, lw=1.4)
        txt(ax, lx + 0.18, y + 0.82, name, size=9.8, weight="bold", color=ec, ha="left")
        txt(ax, lx + 0.18, y + 0.40, desc, size=8.3, color=INK, ha="left")
        txt(ax, lx + 0.18, y + 0.14, "A 型<=36 V / B 型>36 V（按电压分，8 m 以下选 A 型）",
            size=7.6, color=MUTED, ha="left")
    for i in range(len(ys) - 1):
        arrow(ax, lx + lw / 2, ys[i] + 0.02, lx + lw / 2, ys[i + 1] + 1.17,
              color=CGREY, lw=1.2)
    arrow(ax, 2.15, 6.62, lx - 0.05, 6.55, color=C4, lw=1.6)
    arrow(ax, lx + 0.05, 6.55, 2.15, 5.35, color=C2, lw=1.4)

    # 右侧：两条供电路径对比框
    rx = 9.20
    box(ax, rx, 3.05, 3.65, 4.15, "#F8FAFC", CGREY, lw=1.3)
    txt(ax, rx + 1.82, 6.90, "两条供电路径", size=10.4, weight="bold", color=INK)
    box(ax, rx + 0.20, 5.55, 3.25, 1.15, "#EFF6FF", C1, lw=1.3)
    txt(ax, rx + 1.82, 6.38, "集中电源型", size=9.6, weight="bold", color=C1)
    txt(ax, rx + 1.82, 6.05, "主备电在电源内转换", size=8.2, color=INK)
    txt(ax, rx + 1.82, 5.80, "<=5 kW / 竖井<=1 kW", size=8.0, color=MUTED)
    box(ax, rx + 0.20, 4.05, 3.25, 1.15, "#F0FDF6", C2, lw=1.3)
    txt(ax, rx + 1.82, 4.88, "自带电源型", size=9.6, weight="bold", color=C2)
    txt(ax, rx + 1.82, 4.55, "配电箱一级分配电", size=8.2, color=INK)
    txt(ax, rx + 1.82, 4.30, "灯具内电池，主电断自切", size=8.0, color=MUTED)
    txt(ax, rx + 1.82, 3.48, "红线：不装漏保 / 不接外负载",
        size=8.4, color=C4, weight="bold")
    arrow(ax, lx + lw + 0.02, 4.10, rx - 0.02, 4.10, color=C1, lw=1.4)

    # 底部：三条链路说明
    box(ax, 0.45, 1.05, 5.95, 1.35, "#F5F3FF", C5, lw=1.4)
    txt(ax, 3.42, 2.08, "火灾联动改向（集中控制型）", size=9.8, weight="bold", color=C5)
    txt(ax, 3.42, 1.72, "火情位置 → 疏散指示方案 → 可变型标志灯改向",
        size=8.4, color=INK)
    txt(ax, 3.42, 1.38, "多方案场所标志灯点亮/熄灭响应 <=5 s", size=7.9, color=MUTED)
    box(ax, 6.80, 1.05, 5.95, 1.35, "#FFF7ED", C3, lw=1.4)
    txt(ax, 9.77, 2.08, "持续工作时间三档", size=9.8, weight="bold", color=C3)
    txt(ax, 9.77, 1.72, ">100 m：1.5 h  /  医疗等：1.0 h  /  其他：0.5 h",
        size=8.4, color=INK)
    txt(ax, 9.77, 1.38, "另加非火灾点亮 <=30 min，寿命末期容量仍须满足",
        size=7.9, color=MUTED)

    footer(ax, "依据 GB 51309-2018 第2.0.3/3.2/3.3/3.6节、GB 17945-2024 绘制（示意图；参数以检验报告与现场实测为准）")
    save(fig, "arch-system.png")


# ============================================================
# 图2：响应时间链 + 三档持续时间 + EPS 3 倍律
# ============================================================
def fig_timeline():
    fig, ax = newfig()
    header(ax, "图2  响应时间链与持续工作时间",
           "从主电失效到灯具点亮——串联环节；下部为三档持续时间与 EPS 初装 3 倍律")

    # 上部：五个串联环节（一行五个）
    steps = [
        ("1 主电失效", "检测数十 ms", C1, "#EFF6FF"),
        ("2 电源转换", "<=5 s", C5, "#F5F3FF"),
        ("3 联动下发", "集中控制型", C5, "#F5F3FF"),
        ("4 灯具点亮", "高危险<=0.25 s", C4, "#FEF2F2"),
        ("5 方向改向", "多方案<=5 s", C2, "#F0FDF6"),
    ]
    n = len(steps)
    sw, gap = 2.35, 0.16
    total_w = n * sw + (n - 1) * gap
    startx = (W - total_w) / 2
    sy, sh = 6.10, 1.05
    for i, (name, tm, col, fc) in enumerate(steps):
        x = startx + i * (sw + gap)
        box(ax, x, sy, sw, sh, fc, col, lw=1.4)
        txt(ax, x + sw / 2, sy + 0.70, name, size=9.2, weight="bold", color=col)
        txt(ax, x + sw / 2, sy + 0.30, tm, size=9.0, weight="bold", color=INK)
        if i < n - 1:
            arrow(ax, x + sw + 0.01, sy + sh / 2, x + sw + gap - 0.01, sy + sh / 2,
                  color=CGREY, lw=1.2)

    txt(ax, W / 2, 5.70,
        "要点：0.25 s / 5 s 是「灯具光源响应」指标，不含火灾探测报警时间",
        size=9.0, color=C4, weight="bold", ha="center")

    # 中部：三档持续时间柱状对比（全画布坐标直接画）
    bx0, by0 = 0.70, 3.05
    bw, bh = 2.55, 0.55
    bars = [
        (">100 m 民用", 1.5, C4),
        ("医疗/老年等", 1.0, C3),
        ("其他建筑", 0.5, C1),
    ]
    # 修复：原标题在 y=4.85 且文案过长，右端压住第一根 1.5 h 橙柱；
    # 上移到 5.38（柱顶 5.14 之上）并缩短文案，留出间隙。
    txt(ax, bx0, 5.38, "持续工作时间三档（GB 51309 3.2.4）",
        size=10.0, weight="bold", color=INK, ha="left")
    scale = 2.4
    for i, (name, val, col) in enumerate(bars):
        y = by0 + (len(bars) - 1 - i) * (bh + 0.22)
        txt(ax, bx0 + 2.30, y + bh / 2, name, size=8.8, color=INK, ha="right")
        ax.barh(y, val * scale, left=bx0 + 2.45, height=bh, color=col,
                alpha=0.62, edgecolor=col, linewidth=1.0, zorder=3)
        txt(ax, bx0 + 2.45 + val * scale + 0.18, y + bh / 2,
            "%.1f h" % val, size=8.8, color=col, weight="bold", ha="left", zorder=7)

    # 右侧：叠加与 3 倍律说明框
    rx = 7.55
    box(ax, rx, 2.75, 5.05, 2.05, "#FFF7ED", C3, lw=1.5)
    txt(ax, rx + 2.52, 4.48, "两段放电叠加", size=10.0, weight="bold", color=C3)
    txt(ax, rx + 2.52, 4.10, "火灾持续时间 + 非火灾点亮(<=0.5 h)", size=8.8, color=INK)
    txt(ax, rx + 2.52, 3.72, "寿命末期剩余容量仍须满足两段之和", size=8.6, color=INK)
    txt(ax, rx + 2.52, 3.32, "例：医院 1.0 + 0.3 = 1.3 h（寿命末期）",
        size=8.2, color=MUTED)
    box(ax, rx, 1.05, 5.05, 1.35, "#F5F3FF", C5, lw=1.5)
    txt(ax, rx + 2.52, 2.08, "EPS 初装容量 3 倍律", size=10.0, weight="bold", color=C5)
    txt(ax, rx + 2.52, 1.72, "按疏散照明时间 x3（有柴发 x1）", size=8.6, color=INK)
    txt(ax, rx + 2.52, 1.38, "医院 1.3x3=3.9 h；超高层 2.0x3=6.0 h",
        size=8.2, color=MUTED)

    footer(ax, "依据 GB 51309-2018 3.2.3/3.2.4/3.6.6、GB 51348-2019 6.2.2-4/10.4.10 绘制（示意图；时长为工程演示估算）")
    save(fig, "response-timeline.png")


# ============================================================
# 图3：六类应用场景共用骨架
# ============================================================
def fig_scene():
    fig, ax = newfig()
    header(ax, "图3  六类典型应用场景",
           "共用「照度分档 -> 电压分型 -> 持续时间 -> 方向引导」骨架，组合各异")

    spine = ["照度分档", "电压分型", "持续时间", "方向引导"]
    n = len(spine)
    gap = 0.22
    sw = 2.65
    total = n * sw + (n - 1) * gap
    startx = (W - total) / 2
    sy = 4.95
    for i, s in enumerate(spine):
        x = startx + i * (sw + gap)
        col = C2 if s == "方向引导" else (C5 if s == "持续时间" else C1)
        fc = "#F0FDF6" if s == "方向引导" else "#EFF6FF"
        box(ax, x, sy, sw, 0.80, fc, col, lw=1.4)
        txt(ax, x + sw / 2, sy + 0.40, s, size=10.0, weight="bold", color=col)
        if i < n - 1:
            arrow(ax, x + sw + 0.02, sy + 0.40, x + sw + gap - 0.02, sy + 0.40,
                  color=CGREY, lw=1.4)

    top = [
        ("超高层办公楼", "1.5 h + 30 min", "集中电源分散布置", C4, "#FEF2F2"),
        ("医院门诊楼", "避难间 10 lx", "手术部响应<=0.25 s", C1, "#EFF6FF"),
        ("大型商业综合体", "人员密集 3 lx", "可变标志灯改向", C5, "#F5F3FF"),
    ]
    bw, bh = 3.85, 1.05
    xs = [0.55, 4.68, 8.81]
    for (name, pain, sol, col, fc), x in zip(top, xs):
        box(ax, x, 6.30, bw, bh, fc, col, lw=1.4)
        txt(ax, x + bw / 2, 6.99, name, size=9.8, weight="bold", color=col)
        txt(ax, x + bw / 2, 6.70, pain, size=8.2, color=MUTED)
        txt(ax, x + bw / 2, 6.47, sol, size=8.2, color=INK)
        arrow(ax, x + bw / 2, 6.28, x + bw / 2, sy + 0.82, color=CGREY, lw=1.0)

    bot = [
        ("城市交通隧道", "潮湿 IP65 + 米标", "一/二类 1.5 h", C3, "#FFF7ED"),
        ("地下车库", "按其他场所 1.0 lx", "车道非疏散走道", C2, "#F0FDF6"),
        ("学校与养老设施", "老年人照料 10 lx", "延长持续点亮", C1, "#EFF6FF"),
    ]
    for (name, pain, sol, col, fc), x in zip(bot, xs):
        box(ax, x, 2.60, bw, bh, fc, col, lw=1.4)
        txt(ax, x + bw / 2, 3.29, name, size=9.8, weight="bold", color=col)
        txt(ax, x + bw / 2, 3.00, pain, size=8.2, color=MUTED)
        txt(ax, x + bw / 2, 2.77, sol, size=8.2, color=INK)
        arrow(ax, x + bw / 2, 3.67, x + bw / 2, sy + 0.02, color=CGREY, lw=1.0)

    txt(ax, W / 2, 1.85,
        "核心：先按场所定照度档与持续时间，再按安装高度定 A/B 型，最后按火情定方向方案",
        size=9.4, color=C4, weight="bold")
    footer(ax, "依据 GB 51309-2018 3.2/3.3节、GB 55037-2022 第10.1节、GB 17945-2024 绘制（示意图）")
    save(fig, "scene-topology.png")


if __name__ == "__main__":
    fig_arch()
    fig_timeline()
    fig_scene()
    print("all figures done")
