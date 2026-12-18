# -*- coding: utf-8 -*-
"""防火门监控器产品综述 —— 三张矢量示意图

图序严格按正文出现顺序：
  图1 arch-system       系统架构（五层构成 + 六步动作链）（1.5）
  图2 response-timeline 联动响应时间链（3.4）
  图3 scene-topology    六类应用场景共用骨架（五）

配色、坐标系用法沿用成熟模板（见 content-factory §7.3）：
  - newfig() 把整幅画布当成一个 axes（数据坐标 0~W, 0~H），隐藏刻度与轴线；
  - 所有元素（含堆叠条形图）都用同一套数据坐标，绝不混用 add_axes 的图幅比例坐标；
  - 全局字体 Microsoft YaHei；戒用 ↔ / ✓ / ≪ / ₂ 等微软雅黑无字形字符。

Python 教学要点：
  - os.path.dirname(os.path.abspath(__file__))：脚本所在目录，图片输出到本目录；
    用 __file__ 而非裸相对路径，保证从任意工作目录运行都能正确落盘。
  - matplotlib.use("Agg")：无界面后端，自动化环境只出 PNG 不开窗口，
    必须在 import pyplot 之前调用。
  - FancyBboxPatch / FancyArrowPatch：画圆角框与带箭头连线。
  - zip(layers, ys)：把两个等长列表逐项配对，常用于「数据 + 坐标」的循环布局。
  - ax.barh(left=...)：画水平堆叠条，left 就是每段起点的数据坐标 x。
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
C1 = "#1F6FEB"   # 主蓝（分机 / 传输）
C2 = "#0E9F6E"   # 绿（合规 / 集中显示）
C3 = "#E8833A"   # 橙（时间窗 / 权衡）
C4 = "#C2410C"   # 深橙（红线 / 火警触发）
C5 = "#7C3AED"   # 紫（监控中枢 / 执行）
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
    header(ax, "图1  防火门监控系统架构",
           "五层构成（现场终端 / 分机汇聚 / 监控设备 / 集中显示 / 传输供电），从火警到闭门的六步动作链")

    # 左侧：两类门型输入（上下两框，指向第一层）
    box(ax, 0.35, 6.15, 1.7, 1.05, "#FFF7ED", C4, lw=1.6)
    txt(ax, 1.20, 6.82, "常开防火门", size=9.8, weight="bold", color=C4)
    txt(ax, 1.20, 6.48, "释放器+门磁", size=8.2, color=INK)
    txt(ax, 1.20, 6.28, "+闭门器", size=8.0, color=MUTED)
    box(ax, 0.35, 4.75, 1.7, 1.05, "#EFF6FF", C1, lw=1.6)
    txt(ax, 1.20, 5.42, "常闭防火门", size=9.8, weight="bold", color=C1)
    txt(ax, 1.20, 5.08, "门磁+闭门器", size=8.2, color=INK)
    txt(ax, 1.20, 4.88, "双扇加顺序器", size=8.0, color=MUTED)

    # 中部五层架构（自上而下堆叠）
    layers = [
        ("① 现场终端层", "电磁释放器 / 门磁开关 / 电动闭门器", C4, "#FFF7ED"),
        ("② 分机汇聚层", "楼层分机（64 点分界）、DC24V 分配与总线隔离", C1, "#EFF6FF"),
        ("③ 监控设备层", "防火门监控器：联动下发、故障总指示灯、事件记录", C5, "#F5F3FF"),
        ("④ 集中显示层", "消防控制室图形显示，部位化到「某层某门」", C2, "#F0FDF6"),
        ("⑤ 传输供电层", "RS485/CAN 总线、AC220V+UPS、终端 DC24V", C1, "#EFF6FF"),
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
    arrow(ax, 2.05, 5.27, lx - 0.05, 6.35, color=C1, lw=1.6)

    # 右侧：六步动作链
    rx = 9.25
    box(ax, rx, 2.03, 3.55, 5.17, "#F8FAFC", CGREY, lw=1.3)
    txt(ax, rx + 1.78, 6.92, "六步动作链", size=10.4, weight="bold", color=INK)
    steps = [
        ("1", "探测触发", C4), ("2", "联动下发", C1), ("3", "监控执行", C5),
        ("4", "断电释放", C4), ("5", "到位反馈", C3), ("6", "集中显示", C2),
    ]
    sy = [6.18, 5.34, 4.50, 3.66, 2.82, 2.20]
    for i, ((num, label, col), y) in enumerate(zip(steps, sy)):
        box(ax, rx + 0.28, y, 3.0, 0.52, "#FFFFFF", col, lw=1.2, r=0.12)
        txt(ax, rx + 0.52, y + 0.26, num, size=9.4, color=col, weight="bold")
        txt(ax, rx + 1.78, y + 0.26, label, size=9.0, color=col, weight="bold")
        if i < len(steps) - 1:
            arrow(ax, rx + 1.78, y + 0.02, rx + 1.78, sy[i + 1] + 0.54,
                  color=CGREY, lw=1.0)

    footer(ax, "依据 GB 29364-2012、GB 50116-2013 第6.4节、GB 55036-2022 第6.11节绘制（示意图；参数以检验报告与现场实测为准）")
    save(fig, "arch-system.png")


# ============================================================
# 图2：联动响应时间链
# ============================================================
def fig_timeline():
    fig, ax = newfig()
    header(ax, "图2  防火门联动响应时间链",
           "从探测器报警到关门到位——六步串联，总响应约 15.5 s（演示估算）")

    # 上部：六步流程框（一行六个）。每框给名称 + 时间标注。
    steps = [
        ("1 探测触发", "约 2 s", C4, "#FEF2F2"),
        ("2 联动下发", "约 1 s", C1, "#EFF6FF"),
        ("3 监控执行", "<=3 s", C5, "#F5F3FF"),
        ("4 断电释放", "约 0.5 s", C3, "#FFF7ED"),
        ("5 关门到位", "3~20 s", C3, "#FFF7ED"),
        ("6 反馈显示", "约 1 s", C2, "#F0FDF6"),
    ]
    n = len(steps)
    sw, gap = 1.92, 0.13
    total_w = n * sw + (n - 1) * gap
    startx = (W - total_w) / 2
    sy, sh = 6.05, 1.05
    for i, (name, tm, col, fc) in enumerate(steps):
        x = startx + i * (sw + gap)
        box(ax, x, sy, sw, sh, fc, col, lw=1.4)
        txt(ax, x + sw / 2, sy + 0.70, name, size=9.2, weight="bold", color=col)
        txt(ax, x + sw / 2, sy + 0.30, tm, size=9.6, weight="bold", color=INK)
        if i < n - 1:
            arrow(ax, x + sw + 0.01, sy + sh / 2, x + sw + gap - 0.01, sy + sh / 2,
                  color=CGREY, lw=1.2)

    # 中部：水平堆叠时间条。left 用数据坐标 x，与全图共用一套坐标系。
    costs = [2, 1, 3, 0.5, 8, 1]  # 每步耗时（秒），关门取 8 s 中位
    total_t = sum(costs)
    bar_x0, bar_w, bar_y, bar_h = 0.55, 12.1, 3.75, 0.72
    # 修复：原标题 ha="left" 从 0.55 起被画布左缘裁掉「到端」二字；改居中对齐。
    txt(ax, W / 2, bar_y + 0.68,
        "端到端响应 T = %s s（关门取 8 s 中位）" % total_t,
        size=9.6, color=INK, weight="bold", ha="center")
    x = bar_x0
    for (_name, _tm, col, _fc), c in zip(steps, costs):
        segw = bar_w * c / total_t
        # alpha 让填充变浅，edgecolor 保持边框清晰；zorder 保证压在网格线上
        ax.barh(bar_y, segw, left=x, height=bar_h, color=col, alpha=0.55,
                edgecolor=col, linewidth=1.0, zorder=3)
        if segw > 0.75:
            txt(ax, x + segw / 2, bar_y, "%ss" % c, size=8.6, color=col,
                weight="bold", zorder=7)
        else:
            # 过窄段（0.5 s）段内放不下文字，改在条下方标注（上方是标题，会重叠）。
            txt(ax, x + segw / 2, bar_y - bar_h / 2 - 0.22, "%ss" % c,
                size=8.0, color=col, weight="bold", zorder=7)
        x += segw

    # 下部：两个时间尺度对比框，强调「动作反馈 不等于 到位反馈」
    box(ax, 0.55, 1.25, 5.85, 1.80, "#EFF6FF", C1, lw=1.5)
    txt(ax, 3.47, 2.78, "动作反馈（修订稿口径）", size=10.0, weight="bold", color=C1)
    txt(ax, 3.47, 2.38, "启动 3 s 内下发；动作后 10 s 内反馈", size=9.0, color=INK)
    txt(ax, 3.47, 2.02, "针对释放器失电 / 闭门器启动（秒级）", size=8.6, color=MUTED)
    txt(ax, 3.47, 1.62, "来源：GB 29364 修订稿 5.3.2.3 / 5.3.2.5", size=7.8, color=MUTED)

    box(ax, 6.80, 1.25, 5.85, 1.80, "#FFF7ED", C3, lw=1.5)
    txt(ax, 9.72, 2.78, "到位反馈（现行产品标准）", size=10.0, weight="bold", color=C3)
    txt(ax, 9.72, 2.38, "门扇关闭 3~20 s（GB 12955-2024）", size=9.0, color=INK)
    txt(ax, 9.72, 2.02, "针对门扇真正关严到位（十几秒）", size=8.6, color=MUTED)
    txt(ax, 9.72, 1.62, "来源：GB 12955-2024", size=7.8, color=MUTED)

    txt(ax, W / 2, 0.95,
        "关键：动作反馈 不等于 到位反馈——验收看关闭信号是否送达消防控制室（GB 55036 6.11.2）",
        size=9.2, color=C4, weight="bold")
    footer(ax, "依据 GB 50116-2013 6.4.2、GB 29364 修订稿 5.3.2.3/5.3.2.5、GB 12955-2024 绘制（示意图；修订稿未生效，仅作趋势参考）")
    save(fig, "response-timeline.png")


# ============================================================
# 图3：六类应用场景共用骨架
# ============================================================
def fig_scene():
    fig, ax = newfig()
    header(ax, "图3  六类典型应用场景",
           "不同场景共用「门型判定 → 终端配置 → 联动反馈 → 集中显示」骨架，常开/常闭组合各异")

    # 中部共用骨架（横条）
    spine = ["门型判定", "终端配置", "联动反馈", "集中显示"]
    n = len(spine)
    gap = 0.22
    sw = 2.55
    total = n * sw + (n - 1) * gap
    startx = (W - total) / 2
    sy = 4.95
    for i, s in enumerate(spine):
        x = startx + i * (sw + gap)
        col = C2 if s == "集中显示" else (C5 if s == "联动反馈" else C1)
        fc = "#F0FDF6" if s == "集中显示" else "#EFF6FF"
        box(ax, x, sy, sw, 0.80, fc, col, lw=1.4)
        txt(ax, x + sw / 2, sy + 0.40, s, size=10.0, weight="bold", color=col)
        if i < n - 1:
            arrow(ax, x + sw + 0.02, sy + 0.40, x + sw + gap - 0.02, sy + 0.40,
                  color=CGREY, lw=1.4)

    # 上排三类场景
    top = [
        ("高层医院门诊楼", "常开常闭混合、门多", "每层分机 + 常开全联动", C1, "#EFF6FF"),
        ("大型商场", "常闭门常被卡开", "门磁全覆盖 + 故障自动解除", C4, "#FEF2F2"),
        ("数据中心机房", "弱电间门远离消防室", "分机下沉 + 距离校验", C5, "#F5F3FF"),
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
        ("工业厂房", "双扇大门、关门冲击大", "顺序器 + 力度分级选型", C3, "#FFF7ED"),
        ("学校与幼儿园", "疏散门被锁闭风险", "常闭监控 + 门禁联动解锁", C2, "#F0FDF6"),
        ("地下车库", "分区多、环境潮湿", "提高防护 + 屏蔽通讯线", C1, "#EFF6FF"),
    ]
    for (name, pain, sol, col, fc), x in zip(bot, xs):
        box(ax, x, 2.60, bw, bh, fc, col, lw=1.4)
        txt(ax, x + bw / 2, 3.29, name, size=9.8, weight="bold", color=col)
        txt(ax, x + bw / 2, 3.00, pain, size=8.2, color=MUTED)
        txt(ax, x + bw / 2, 2.77, sol, size=8.2, color=INK)
        arrow(ax, x + bw / 2, 3.67, x + bw / 2, sy + 0.02, color=CGREY, lw=1.0)

    txt(ax, W / 2, 1.85,
        "核心：反馈到位只是状态代理，关严挡烟仍靠顺序器、闭门器、密封件与门缝实测",
        size=9.6, color=C4, weight="bold")
    footer(ax, "依据 GB 50016-2014(2018版) 6.5.1、GB 50116-2013 6.4、GB 25506-2010 与品类通用做法绘制（示意图）")
    save(fig, "scene-topology.png")


if __name__ == "__main__":
    fig_arch()
    fig_timeline()
    fig_scene()
    print("all figures done")
