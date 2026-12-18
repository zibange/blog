# -*- coding: utf-8 -*-
"""电气火灾监控系统产品综述 —— 三张矢量示意图

图序严格按正文出现顺序：
  图1 arch-system       系统架构（五层构成 + 六步动作链）（1.5）
  图2 threshold-matrix  三类主流探测原理与阈值整定（三、核心技术原理）
  图3 scene-topology    六类应用场景共用骨架（五）

配色、坐标系用法沿用成熟模板（见 content-factory §7.3）：
  - newfig() 把整幅画布当成一个 axes（数据坐标 0~W, 0~H），隐藏刻度与轴线；
  - 所有元素（含条形图）都用同一套数据坐标，绝不混用 add_axes 的图幅比例坐标；
  - 全局字体 Microsoft YaHei；戒用 ↔ / ✓ / ≪ / ₂ / ① 后接特殊符号等微软雅黑无字形字符。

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
C1 = "#1F6FEB"   # 主蓝（剩余电流 / 传输）
C2 = "#0E9F6E"   # 绿（合规 / 正常 / 监控设备）
C3 = "#E8833A"   # 橙（测温 / 权衡）
C4 = "#C2410C"   # 深橙（红线 / 超标 / 告警）
C5 = "#7C3AED"   # 紫（电弧 / 控制中枢）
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
    """统一保存：本图为满画布，直接 savefig 不用 bbox_inches。"""
    path = os.path.join(OUT, name)
    fig.savefig(path, facecolor=BG, dpi=140)
    plt.close(fig)
    print("saved:", path)


# ============================================================
# 图1：系统架构 —— 五层构成 + 六步动作链
# ============================================================
def fig_arch():
    fig, ax = newfig()
    header(ax, "图1  电气火灾监控系统架构",
           "五层构成（探测前端 / 监控设备 / 图形显示 / 传输接入 / 供电线路），从隐患到报警的六步动作链")

    # 左侧：线路隐患输入
    box(ax, 0.35, 6.15, 1.7, 1.05, "#FFF7ED", C4, lw=1.6)
    txt(ax, 1.20, 6.78, "线路隐患", size=10.0, weight="bold", color=C4)
    txt(ax, 1.20, 6.42, "漏流 / 过热", size=8.6, color=INK)
    txt(ax, 1.20, 6.22, "或串联电弧", size=8.0, color=MUTED)

    # 中部五层架构（自上而下堆叠）
    layers = [
        ("① 探测前端层", "剩余电流式 / 测温式 / 故障电弧式 + 新型探测", C1, "#EFF6FF"),
        ("② 监控设备层", "电气火灾监控设备：显示部位、记录时间、声光报警", C2, "#F0FDF6"),
        ("③ 图形显示层", "图形显示装置：实时数值 + 报警部位，与火警区别显示", C5, "#F5F3FF"),
        ("④ 传输接入层", "独立总线接入监控器，信息上传消防控制室", C1, "#EFF6FF"),
        ("⑤ 供电线路层", "主备电 + 故障自检，导线敷设同火灾报警系统", C3, "#FFF7ED"),
    ]
    lx, lw = 2.45, 6.35
    ys = [6.15, 5.12, 4.09, 3.06, 2.03]
    for (name, desc, ec, fc), y in zip(layers, ys):
        box(ax, lx, y, lw, 0.88, fc, ec, lw=1.4)
        txt(ax, lx + 0.18, y + 0.60, name, size=9.6, weight="bold", color=ec, ha="left")
        txt(ax, lx + 0.18, y + 0.28, desc, size=8.3, color=INK, ha="left")
    # 层间箭头（自上而下）
    for i in range(len(ys) - 1):
        arrow(ax, lx + lw / 2, ys[i] + 0.02, lx + lw / 2, ys[i + 1] + 0.90,
              color=CGREY, lw=1.2)
    arrow(ax, 2.05, 6.67, lx - 0.05, 6.55, color=C4, lw=1.6)

    # 右侧：六步动作链
    rx = 9.25
    box(ax, rx, 2.03, 3.55, 5.17, "#F8FAFC", CGREY, lw=1.3)
    txt(ax, rx + 1.78, 6.92, "六步动作链", size=10.4, weight="bold", color=INK)
    steps = [
        ("1", "线路异常", C4), ("2", "前端探测", C1), ("3", "阈值判断", C3),
        ("4", "就地报警", C4), ("5", "部位显示", C5), ("6", "人工处置", C2),
    ]
    sy = [6.18, 5.34, 4.50, 3.66, 2.82, 2.20]
    for i, ((num, label, col), y) in enumerate(zip(steps, sy)):
        box(ax, rx + 0.28, y, 3.0, 0.52, "#FFFFFF", col, lw=1.2, r=0.12)
        txt(ax, rx + 0.52, y + 0.26, num, size=9.4, color=col, weight="bold")
        txt(ax, rx + 1.78, y + 0.26, label, size=9.0, color=col, weight="bold")
        if i < len(steps) - 1:
            arrow(ax, rx + 1.78, y + 0.02, rx + 1.78, sy[i + 1] + 0.54,
                  color=CGREY, lw=1.0)

    footer(ax, "依据 GB 14287 系列、GB 50116-2013 第9章、GB 51348-2019 第13.5节绘制（示意图；参数以检验报告与现场实测为准）")
    save(fig, "arch-system.png")


# ============================================================
# 图2：三类主流探测原理与阈值整定
# ============================================================
def fig_threshold():
    fig, ax = newfig()
    header(ax, "图2  三类主流探测原理与阈值整定",
           "剩余电流式 / 测温式 / 故障电弧式——三种物理现象，三种门限，互补不可互替")

    cols = [
        (0.35, C1, "#EFF6FF", "剩余电流式 (GB 14287.2)",
         ["测：三相+N 矢量和", "门限：300~500 mA", "整定：>=2×自然漏流",
          "盲区：不接地串联电弧"]),
        (4.55, C3, "#FFF7ED", "测温式 (GB 14287.3)",
         ["测：接头/端子温度", "门限：耐温的 70%~80%", "整定：0~150 ℃ 连续可调",
          "盲区：非发热型劣化"]),
        (8.75, C5, "#F5F3FF", "故障电弧式 (GB 14287.4)",
         ["测：半周期波形特征", "门限：1s 内>=14 半周期", "报警：30 s 内发出",
          "约束：线路长度<=100 m"]),
    ]
    for x, col, fc, title, lines in cols:
        box(ax, x, 2.10, 3.85, 4.75, fc, col, lw=1.6)
        txt(ax, x + 1.93, 6.52, title, size=9.6, weight="bold", color=col)
        ax.plot([x + 0.25, x + 3.60], [6.30, 6.30], color=GRID, lw=1.0)
        for i, line in enumerate(lines):
            txt(ax, x + 0.30, 5.80 - i * 0.78, "· " + line,
                size=9.0, color=INK, ha="left")

    # 底部结论框
    box(ax, 0.35, 1.05, 12.25, 0.80, "#F8FAFC", C4, lw=1.4)
    txt(ax, 6.58, 1.45, "没有万能探测器：漏电看电流、过热看温度、串联电弧看波形——按场景对号入座",
        size=10.0, color=C4, weight="bold")

    footer(ax, "依据 GB 14287.2/.3/.4-2014、GB 50116-2013 9.2/9.3、GB 51348-2019 13.5.6 绘制（示意图）")
    save(fig, "threshold-matrix.png")


# ============================================================
# 图3：六类应用场景共用骨架
# ============================================================
def fig_scene():
    fig, ax = newfig()
    header(ax, "图3  六类典型应用场景",
           "不同场景共用「探测→监控→显示→上传→处置」骨架，探测原理按场景对号入座")

    # 中部共用骨架（横条）
    spine = ["探测", "监控", "显示", "上传", "处置"]
    n = len(spine)
    gap = 0.18
    sw = 2.05
    total = n * sw + (n - 1) * gap
    startx = (W - total) / 2
    sy = 4.95
    for i, s in enumerate(spine):
        x = startx + i * (sw + gap)
        col = C2 if s == "处置" else (C5 if s == "显示" else C1)
        fc = "#F0FDF6" if s == "处置" else "#EFF6FF"
        box(ax, x, sy, sw, 0.80, fc, col, lw=1.4)
        txt(ax, x + sw / 2, sy + 0.40, s, size=10.0, weight="bold", color=col)
        if i < n - 1:
            arrow(ax, x + sw + 0.02, sy + 0.40, x + sw + gap - 0.02, sy + 0.40,
                  color=CGREY, lw=1.4)

    # 上排三类场景
    top = [
        ("大型商场", "首端漏流大、末端回路多", "首端下移 + 末端电弧", C1, "#EFF6FF"),
        ("数据中心机房", "忌断电、连续运行", "测温+电弧、只报警", C5, "#F5F3FF"),
        ("工业厂房仓库", "大电流、接头发热", "就近测 + 接头测温", C3, "#FFF7ED"),
    ]
    bw, bh = 3.85, 1.05
    xs = [0.55, 4.68, 8.81]
    for (name, pain, sol, col, fc), x in zip(top, xs):
        box(ax, x, 6.30, bw, bh, fc, col, lw=1.4)
        txt(ax, x + bw / 2, 6.99, name, size=9.8, weight="bold", color=col)
        txt(ax, x + bw / 2, 6.70, pain, size=8.2, color=MUTED)
        txt(ax, x + bw / 2, 6.47, sol, size=8.2, color=INK)
        arrow(ax, x + bw / 2, 6.28, x + bw / 2, sy + 0.82, color=CGREY, lw=1.0)

    # 下排三类场景
    bot = [
        ("老旧小区改造", "自然漏流高、无消防室", "实测整定 + 独立式", C2, "#F0FDF6"),
        ("电动车充电", "短路起火风险高", "末端限流式保护", C4, "#FEF2F2"),
        ("古建筑文物", "忌水、木结构", "绝缘监测 + 早期预警", C1, "#EFF6FF"),
    ]
    for (name, pain, sol, col, fc), x in zip(bot, xs):
        box(ax, x, 2.60, bw, bh, fc, col, lw=1.4)
        txt(ax, x + bw / 2, 3.29, name, size=9.8, weight="bold", color=col)
        txt(ax, x + bw / 2, 3.00, pain, size=8.2, color=MUTED)
        txt(ax, x + bw / 2, 2.77, sol, size=8.2, color=INK)
        arrow(ax, x + bw / 2, 3.67, x + bw / 2, sy + 0.02, color=CGREY, lw=1.0)

    txt(ax, W / 2, 1.85, "核心：没有「万能探测器」，只有「原理与场景的对号入座」",
        size=9.6, color=C4, weight="bold")
    footer(ax, "依据 GB 50016-2014(2018版)、GB 51348-2019 与品类通用做法绘制（示意图）")
    save(fig, "scene-topology.png")


if __name__ == "__main__":
    fig_arch()
    fig_threshold()
    fig_scene()
    print("all figures done")
