# -*- coding: utf-8 -*-
"""火灾自动报警系统产品综述 —— 三张矢量示意图

图序严格按正文出现顺序：
  图1 arch-system     系统架构（六层构成 + 七步动作链）（1.4）
  图2 coverage-loop   布点/半径校核（左，算例1/2）+ 回路容量三条红线（右，算例4）（2.3）
  图3 scene-topology  六类应用场景共用骨架（五）

配色、坐标系用法沿用成熟模板（见 content-factory §7.3）：
  - newfig() 把整幅画布当成一个 axes（数据坐标 0~W, 0~H），隐藏刻度与轴线；
  - 所有元素（含条形图）都用同一套数据坐标，绝不混用 add_axes 的图幅比例坐标；
  - 全局字体 Microsoft YaHei；戒用 ↔ / ✓ / ≪ / ₂ 等微软雅黑无字形字符。

Python 教学要点：
  - os.path.dirname(os.path.abspath(__file__))：脚本所在目录，图片输出到本目录；
    用 __file__ 而非裸相对路径，保证从任意工作目录运行都能正确落盘。
  - matplotlib.use("Agg")：无界面后端，自动化环境只出 PNG 不开窗口，
    必须在 import pyplot 之前调用。
  - FancyBboxPatch / FancyArrowPatch：画圆角框与带箭头连线。
  - zip(layers, ys)：把两个等长列表逐项配对，常用于「数据 + 坐标」的循环布局。
"""
import os
import matplotlib
matplotlib.use("Agg")  # 必须在 import pyplot 之前设置后端
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False

# __file__ 是当前脚本路径；abspath 取绝对路径；dirname 取所在文件夹
OUT = os.path.dirname(os.path.abspath(__file__))
W, H = 13.2, 8.6

# ---- light 主题配色（浅底深字，适配浅色 IDE 主题）----
BG = "#FFFFFF"
INK = "#1F2933"
MUTED = "#5A6570"
GRID = "#E3E8EE"
C1 = "#1F6FEB"   # 主蓝（探测 / 传输）
C2 = "#0E9F6E"   # 绿（合规 / 正常 / 主机）
C3 = "#E8833A"   # 橙（联动 / 权衡）
C4 = "#C2410C"   # 深橙（红线 / 超标 / 告警）
C5 = "#7C3AED"   # 紫（联动 / 控制中枢）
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
    """圆角矩形：x/y 为左下角，w/h 为宽高，fc/ec 为填充与描边色。"""
    p = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                       linewidth=lw, edgecolor=ec, facecolor=fc,
                       alpha=alpha, linestyle=ls, zorder=2)
    ax.add_patch(p)
    return p


def txt(ax, x, y, s, size=9.4, color=INK, weight="normal",
        ha="center", va="center", zorder=6, rotation=0):
    """统一文字样式：显式指定字体族，避免中文丢失。rotation 用于斜线旁标注。"""
    ax.text(x, y, s, fontsize=size, color=color, weight=weight,
            ha=ha, va=va, zorder=zorder, fontfamily="Microsoft YaHei",
            rotation=rotation)


def arrow(ax, x1, y1, x2, y2, color=C1, lw=1.5, style="-|>"):
    """带箭头连线。connectionstyle 让连线略带弧度更自然。"""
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
    """统一保存：bbox_inches='tight' 会裁掉空白，但这里是满画布，直接 savefig。"""
    path = os.path.join(OUT, name)
    fig.savefig(path, facecolor=BG, dpi=140)
    plt.close(fig)
    print("saved:", path)


# ============================================================
# 图1：系统架构 —— 六层构成 + 七步动作链
# ============================================================
def fig_arch():
    fig, ax = newfig()
    header(ax, "图1  火灾自动报警系统架构",
           "六层构成（探测→主机→警报→联动→供电传输→图形维保），从探测到联动的七步动作链")

    # 左侧：火情输入
    box(ax, 0.35, 6.15, 1.7, 1.05, "#FEF2F2", C4, lw=1.6)
    txt(ax, 1.20, 6.78, "火情出现", size=10.0, weight="bold", color=C4)
    txt(ax, 1.20, 6.42, "烟 / 温 / 明火", size=8.6, color=INK)
    txt(ax, 1.20, 6.22, "或手报按钮", size=8.0, color=MUTED)

    # 中部六层架构（自上而下堆叠）
    layers = [
        ("① 探测触发层", "感烟/感温/火焰/线型感温 + 手动报警按钮", C1, "#EFF6FF"),
        ("② 报警主机层", "火灾报警控制器：判定、显示部位、记录时间", C2, "#F0FDF6"),
        ("③ 声光警报层", "声光警报器 + 消防应急广播（高于背景噪声）", C3, "#FFF7ED"),
        ("④ 消防联动层", "联动控制器 + 模块：喷淋/防排烟/卷帘/电梯/切非", C5, "#F5F3FF"),
        ("⑤ 供电传输层", "主备电自动切换 + 火警传输到远程监控中心", C1, "#EFF6FF"),
        ("⑥ 图形维保层", "CRT 图形显示 + 事件记录 + 定期检测维保", C4, "#FEF2F2"),
    ]
    lx, lw = 2.45, 6.35
    ys = [6.15, 5.22, 4.29, 3.36, 2.43, 1.50]
    for (name, desc, ec, fc), y in zip(layers, ys):
        box(ax, lx, y, lw, 0.80, fc, ec, lw=1.4)
        txt(ax, lx + 0.18, y + 0.42, name, size=9.6, weight="bold", color=ec, ha="left")
        txt(ax, lx + 0.18, y + 0.16, desc, size=8.4, color=INK, ha="left")
    # 层间箭头（自上而下）
    for i in range(len(ys) - 1):
        arrow(ax, lx + lw / 2, ys[i] + 0.02, lx + lw / 2, ys[i + 1] + 0.82,
              color=CGREY, lw=1.2)
    arrow(ax, 2.05, 6.67, lx - 0.05, 6.55, color=C4, lw=1.6)

    # 右侧：七步动作链
    rx = 9.25
    box(ax, rx, 1.50, 3.55, 5.45, "#F8FAFC", CGREY, lw=1.3)
    # 修复：标题上移到框内顶部 y=6.72，步骤框整体下移并压缩间距，避免标题压住第一个框
    txt(ax, rx + 1.78, 6.72, "七步动作链", size=10.4, weight="bold", color=INK)
    steps = [
        "① 探测触发", "② 主机确认", "③ 发布警报", "④ 图形显示",
        "⑤ 联动输出", "⑥ 动作反馈", "⑦ 记录远传",
    ]
    sy = [6.00, 5.28, 4.56, 3.84, 3.12, 2.40, 1.68]
    for i, (s, y) in enumerate(zip(steps, sy)):
        col = C5 if i in (4, 5) else (C2 if i == 1 else C1)
        box(ax, rx + 0.28, y, 3.0, 0.56, "#FFFFFF", col, lw=1.2, r=0.12)
        txt(ax, rx + 1.78, y + 0.28, s, size=9.0, color=col, weight="bold")
        if i < len(steps) - 1:
            arrow(ax, rx + 1.78, y + 0.02, rx + 1.78, sy[i + 1] + 0.58,
                  color=CGREY, lw=1.0)

    footer(ax, "依据 GB 50116-2013、GB 55036-2022、GB 50166-2019 绘制（示意图；参数以检验报告与现场设计为准）")
    save(fig, "arch-system.png")


# ============================================================
# 图2：布点/半径校核（左）+ 回路容量三条红线（右）
# ============================================================
def fig_coverage_loop():
    fig, ax = newfig()
    header(ax, "图2  布点半径校核与回路容量红线",
           "左：感烟保护半径与安装间距（算例1/2）　右：控制器 / 回路 / 隔离器三层容量（算例4）")

    # ---- 左栏：保护半径与间距 ----
    txt(ax, 3.15, 7.30, "保护半径与安装间距校核", size=10.6, weight="bold", color=C1)
    # 画一个 8x10 的矩形网格示意（按比例缩放），四角探测器 + 中心最远点
    ox, oy = 0.75, 3.35
    sx, sy = 0.34, 0.30  # 比例：8m -> 2.72, 10m -> 3.0
    rw, rh = 8 * sx, 10 * sy
    box(ax, ox, oy, rw, rh, "#EFF6FF", C1, lw=1.5)
    # 四角探测器（圆点用 scatter）
    corners = [(ox, oy), (ox + rw, oy), (ox, oy + rh), (ox + rw, oy + rh)]
    cx = [c[0] for c in corners]
    cy = [c[1] for c in corners]
    ax.scatter(cx, cy, s=70, color=C1, zorder=7, edgecolor="white", linewidth=1.0)
    # 中心最远点
    mx, my = ox + rw / 2, oy + rh / 2
    ax.scatter([mx], [my], s=95, color=C4, zorder=8, edgecolor="white", linewidth=1.0)
    txt(ax, mx, my + 0.22, "最远点 6.4 m", size=8.2, color=C4, weight="bold")
    # 标注边长
    txt(ax, ox + rw / 2, oy - 0.22, "a=8 m", size=8.6, color=INK)
    txt(ax, ox - 0.35, oy + rh / 2, "b=10 m", size=8.6, color=INK, rotation=90)
    # 说明行
    txt(ax, 3.15, 2.55, "R=6.7 m，D=2R=13.4 m", size=9.0, color=INK)
    txt(ax, 3.15, 2.15, "R_max=√((a/2)²+(b/2)²)=6.4 m < 6.7 m", size=8.6, color=C2, weight="bold")
    txt(ax, 3.15, 1.70, "N=S/(K·A)=1200/80=15 只（下限）", size=8.6, color=INK)
    txt(ax, 3.15, 1.25, "感温 A=20 ㎡ → 厨房 300 ㎡ 需 15 只", size=8.4, color=C3)

    # ---- 右栏：回路容量三条红线（堆叠条形）----
    txt(ax, 9.75, 7.30, "回路容量三条红线", size=10.6, weight="bold", color=C5)
    bars = [
        ("控制器总地址", 3200, C2, "#F0FDF6"),
        ("单回路上限", 200, C1, "#EFF6FF"),
        ("隔离器保护", 32, C3, "#FFF7ED"),
    ]
    bx, bw = 7.05, 4.55
    maxv = 3200
    for i, (name, val, col, fc) in enumerate(bars):
        y = 5.95 - i * 1.30
        txt(ax, bx, y + 0.42, name, size=8.8, color=INK, ha="left", weight="bold")
        # 背景条
        box(ax, bx, y, bw, 0.36, "#F1F5F9", GRID, lw=0.8, r=0.08)
        # 数值条（用对数视觉，避免 32 太短看不见）
        frac = 0.18 + 0.82 * (i + 1) / 3
        box(ax, bx, y, bw * frac, 0.36, fc, col, lw=1.2, r=0.08)
        txt(ax, bx + bw + 0.05, y + 0.18, f"≤ {val} 点", size=8.6, color=col, ha="left", weight="bold")
    # 余量与隔离器数
    box(ax, 7.05, 1.55, 5.35, 0.98, "#F8FAFC", CGREY, lw=1.2)
    txt(ax, 9.72, 2.22, "单回路留 ≥10% 余量 → 实用 180 点", size=8.6, color=INK)
    txt(ax, 9.72, 1.80, "2000 点：12 回路 / 63 只隔离器", size=8.6, color=C5, weight="bold")

    footer(ax, "依据 GB 50116-2013 表6.2.2、式6.2.2、3.1.5、3.1.6 绘制（示意图；条形长度为视觉示意，非等比）")
    save(fig, "coverage-loop.png")


# ============================================================
# 图3：六类应用场景共用骨架
# ============================================================
def fig_scene():
    fig, ax = newfig()
    header(ax, "图3  六类典型应用场景",
           "不同场景共用「探测→主机确认→警报→联动→远程监控→维保」骨架，探测原理按场景对号入座")

    # 中部共用骨架（横条）
    spine = ["探测", "主机确认", "警报", "联动", "远传", "维保"]
    n = len(spine)
    gap = 0.16
    sw = 1.85
    total = n * sw + (n - 1) * gap
    startx = (W - total) / 2
    sy = 5.05
    for i, s in enumerate(spine):
        x = startx + i * (sw + gap)
        col = C5 if s == "联动" else (C2 if s == "主机确认" else C1)
        fc = "#F5F3FF" if s == "联动" else "#EFF6FF"
        box(ax, x, sy, sw, 0.82, fc, col, lw=1.4)
        txt(ax, x + sw / 2, sy + 0.41, s, size=10.0, weight="bold", color=col)
        if i < n - 1:
            arrow(ax, x + sw + 0.02, sy + 0.41, x + sw + gap - 0.02, sy + 0.41,
                  color=CGREY, lw=1.4)

    # 上排三类场景
    top = [
        ("民用建筑", "商场/酒店/医院/学校", "集中报警 + 全联动", C1, "#EFF6FF"),
        ("工业厂房仓库", "大空间高火灾荷载", "感烟/感温 + 火焰探测", C3, "#FFF7ED"),
        ("数据中心机房", "阴燃早期、忌水", "吸气式极早期 + 气体灭火", C5, "#F5F3FF"),
    ]
    bw, bh = 3.85, 1.05
    xs = [0.55, 4.68, 8.81]
    for (name, pain, sol, col, fc), x in zip(top, xs):
        box(ax, x, 6.35, bw, bh, fc, col, lw=1.4)
        txt(ax, x + bw / 2, 7.04, name, size=9.8, weight="bold", color=col)
        txt(ax, x + bw / 2, 6.75, pain, size=8.2, color=MUTED)
        txt(ax, x + bw / 2, 6.52, sol, size=8.2, color=INK)
        arrow(ax, x + bw / 2, 6.33, x + bw / 2, sy + 0.84, color=CGREY, lw=1.0)

    # 下排三类场景
    bot = [
        ("地下空间车库", "油烟尾气、信号弱", "感温为主 + 隔离分段", C2, "#F0FDF6"),
        ("古建筑文物", "忌水忌损伤", "线型感温 + 火焰探测", C4, "#FEF2F2"),
        ("特殊场所", "防爆/洁净要求", "防爆型 + 专用认证", C1, "#EFF6FF"),
    ]
    for (name, pain, sol, col, fc), x in zip(bot, xs):
        box(ax, x, 2.55, bw, bh, fc, col, lw=1.4)
        txt(ax, x + bw / 2, 3.24, name, size=9.8, weight="bold", color=col)
        txt(ax, x + bw / 2, 2.95, pain, size=8.2, color=MUTED)
        txt(ax, x + bw / 2, 2.72, sol, size=8.2, color=INK)
        arrow(ax, x + bw / 2, 3.62, x + bw / 2, sy + 0.02, color=CGREY, lw=1.0)

    txt(ax, W / 2, 1.85, "核心：没有「万能探测器」，只有「原理与场景的对号入座」", size=9.6,
        color=C4, weight="bold")
    footer(ax, "依据 GB 55037-2022、GB 50116-2013 与品类通用做法绘制（示意图）")
    save(fig, "scene-topology.png")


if __name__ == "__main__":
    fig_arch()
    fig_coverage_loop()
    fig_scene()
    print("all figures done")
