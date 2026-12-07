# -*- coding: utf-8 -*-
"""入侵报警主机产品综述 —— 三张矢量示意图

图序严格按正文出现顺序：
  图1 arch-system        系统架构（前端探测器→防区接入→主控状态机→本地响应/远程上报 + 四种接入形态）（1.4）
  图2 response-timeline  报警响应 2 s 四段预算（左，算例 3）+ 安全等级事件记录容量（右，算例 8）
  图3 scene-topology     六类应用场景共用骨架（五）

配色、坐标系用法沿用成熟模板（见 content-factory §7.3）：
  - newfig() 把整幅画布当成一个 axes（数据坐标 0~W, 0~H）；
  - footer() 单独开一个 add_axes（图幅比例），不与绘图区混用 tight 裁剪；
  - 嵌入式曲线图用 fig.add_axes([left,bottom,width,height])（图幅比例定位）；
  - 全局字体 Microsoft YaHei；戒用 ↔ / ✓ / ≪ / ₂ 等无字形字符（用文字/箭头代替）。

Python 教学要点：
  - os.path.dirname(os.path.abspath(__file__))：脚本所在目录，图片输出到本目录；
    用 __file__ 而非裸相对路径，保证从任意工作目录运行都能正确落盘。
  - matplotlib.use("Agg")：无界面后端，自动化/服务器环境只出 PNG 不开窗口，
    必须在 import pyplot 之前调用。
  - FancyBboxPatch / FancyArrowPatch：画圆角框与带箭头连线。
  - add_axes([l,b,w,h]) 用的是「图幅比例 0~1」而非数据坐标，
    所以要把数据坐标的 lx/W、bottom/H 换算成 0~1 比例再传进去——
    这是「两种坐标系不要混用」的关键。
"""
import os
import numpy as np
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
C1 = "#1F6FEB"   # 主蓝（前端 / 网络型）
C2 = "#0E9F6E"   # 绿（合格 / 合规 / 分线型）
C3 = "#E8833A"   # 橙（权衡 / 轮询）
C4 = "#C2410C"   # 深橙（红线 / 超标 / 告警）
C5 = "#7C3AED"   # 紫（主控 / 平台）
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
        ha="center", va="center", zorder=6):
    """统一文字样式：显式指定字体族，避免中文丢失。"""
    ax.text(x, y, s, fontsize=size, color=color, weight=weight,
            ha=ha, va=va, zorder=zorder, fontfamily="Microsoft YaHei")


def title(ax, t, sub=None):
    """图标题 + 副标题。顶边控制在 ~7.4 以内，避免与其他元素冲突。"""
    txt(ax, W / 2, H - 0.52, t, size=14.0, weight="bold", ha="center")
    if sub:
        txt(ax, W / 2, H - 1.00, sub, size=8.4, color=MUTED, ha="center")


def footer(ax, s):
    """底部说明条：单独开一个 axes（图幅比例），避免与绘图区坐标系混用。"""
    ax2 = ax.figure.add_axes([0.055, 0.018, 0.89, 0.052], zorder=1)
    ax2.set_xlim(0, 1)
    ax2.set_ylim(0, 1)
    ax2.axis("off")
    p = FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0,rounding_size=0.16",
                       linewidth=1.0, edgecolor=GRID, facecolor="#F6F8FA", zorder=1)
    ax2.add_patch(p)
    ax2.text(0.5, 0.5, s, fontsize=7.1, color=MUTED, ha="center", va="center",
             fontfamily="Microsoft YaHei", zorder=3)


def arrow(ax, x1, y1, x2, y2, color=MUTED, lw=1.5, ls="-", ms="-|>", zorder=4):
    """带箭头连线：ms 是 arrowstyle，mutation_scale 控制箭头大小。"""
    a = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=ms, mutation_scale=11,
                        linewidth=lw, color=color, linestyle=ls,
                        connectionstyle="arc3,rad=0.0", zorder=zorder,
                        shrinkA=0, shrinkB=0)
    ax.add_patch(a)
    return a


def style_axis(a):
    """统一嵌入式曲线图的网格与刻度样式（浅底深字）。"""
    a.set_facecolor("#FFFFFF")
    a.grid(True, color=GRID, lw=0.8, alpha=0.9, zorder=0)
    for sp in a.spines.values():
        sp.set_color(GRID)
    a.tick_params(axis="both", labelsize=8.0, colors=MUTED)


# ============================================================
# 图 1：系统架构 + 四种接入形态
# ============================================================
def fig1():
    fig, ax = newfig()
    title(ax, "图 1  入侵报警主机系统架构 + 四种接入形态",
          "前端探测器经防区接入与主控状态机，驱动本地响应并上报接警中心；下方对比四种接入形态的工程取舍")

    # --- 上半部：主通道（自左向右五个节点）---
    # 节点框顶边 = ny + 1.15 = 7.10，低于副标题(y=7.6)留出 0.50 间距
    ny = 5.95
    nodes = [
        (0.45, 2.05, "前端探测器", "门磁/红外/对射\n紧急按钮/烟感", C1, "#EFF6FF"),
        (2.95, 2.05, "防区接入", "分线/总线/无线\nEOL 四态监督", C5, "#F5F3FF"),
        (5.45, 2.05, "主控状态机", "布撤防/防区类型\n防拆/故障/记录", C5, "#F5F3FF"),
        (7.95, 2.05, "本地响应", "警号/联动/显示\n手动复位", C3, "#FFF7ED"),
        (10.45, 2.30, "远程上报", "电话/网络/4G\n接警中心 ARC", C2, "#ECFDF5"),
    ]
    for x, w, name, desc, c, fill in nodes:
        box(ax, x, ny, w, 1.15, fill, c, lw=1.8)
        txt(ax, x + w / 2, ny + 0.78, name, size=10.0, weight="bold", color=c)
        txt(ax, x + w / 2, ny + 0.32, desc, size=7.6, color=INK)
    # 节点间箭头
    for x1, x2 in [(2.50, 2.95), (5.00, 5.45), (7.50, 7.95), (10.00, 10.45)]:
        arrow(ax, x1, ny + 0.58, x2, ny + 0.58, color=C5, lw=1.6)

    # --- 下半部：四种接入形态（四列）---
    base = 3.15
    txt(ax, W / 2, base + 2.35, "四种接入形态", size=11.0, weight="bold", color=INK)
    forms = [
        (0.35, 3.05, "分线制 <16 防区", ["每防区一对线直连", "判别简单、定位到线", "线材多、距离受限"], C2, "#ECFDF5"),
        (3.55, 3.05, "总线制 <128 防区", ["地址模块挂 RS-485", "省线、要算轮询周期", "断一线影响一段"], C1, "#EFF6FF"),
        (6.75, 3.05, "无线制", ["发射机→接收机→主机", "免布线、电池供电", "管 WD 故障与电池"], C5, "#F5F3FF"),
        (9.95, 3.05, "公共网络制", ["局域网/电话网上报", "报警优先、远程快", "要链路监督与安全"], C3, "#FFF7ED"),
    ]
    for x, w, name, items, c, fill in forms:
        box(ax, x, base, w, 2.05, fill, c, lw=1.8)
        txt(ax, x + w / 2, base + 1.68, name, size=9.6, weight="bold", color=c)
        for i, it in enumerate(items):
            txt(ax, x + 0.18, base + 1.18 - i * 0.42, it, size=7.8, color=INK, ha="left")

    footer(ax, "注：紧急按钮/防拆/火警须设为 24 h 防区，不受布撤防影响；报警后必须手动复位（GB 50394，算例 5）。")
    fig.savefig(os.path.join(OUT, "arch-system.png"), dpi=140, facecolor=BG)
    plt.close(fig)


# ============================================================
# 图 2：报警响应 2 s 四段预算（左）+ 事件记录容量分级（右）
# ============================================================
def fig2():
    fig, ax = newfig()
    title(ax, "图 2  响应预算 2 s 红线 + 事件记录容量分级",
          "左：四段时间预算与总线轮询超标风险（算例 3/4）；右：安全等级记录容量对 30 d 留存的满足度（算例 8）")

    lx, lw = 0.95, 5.65
    txt(ax, lx + lw / 2, 6.62, "① 报警响应四段预算（算例 3）",
        size=10.0, weight="bold", color=C4)
    # 嵌入式水平堆叠条形：底部 3.35、高 2.85，x 轴标签落在 y≈3.1；
    # 下方结论框顶 2.80 与 x 轴标签留 0.30 间隙，避免历史踩过的压字坑。
    # lx 从 0.55 挪到 0.95：给左侧 ytick 标签留空间，避免被画布边缘裁切。
    a1 = fig.add_axes([lx / W, 3.35 / H, lw / W, 2.85 / H])
    style_axis(a1)
    # 窄段的文字改用短标签（两行：名称/秒数），避免三行折行把 0.3 s 窄段挤爆。
    segs = [("探测\n0.3", 0.3, C1), ("总线\n0.8", 0.8, C3),
            ("处理\n0.2", 0.2, C5), ("上报\n0.5", 0.5, C2)]
    left = 0.0
    for label, val, color in segs:
        a1.barh(0, val, left=left, height=0.42, color=color, edgecolor="white", zorder=3)
        a1.text(left + val / 2, 0, label, fontsize=7.2,
                color="white", weight="bold", ha="center", va="center", zorder=4)
        left += val
    # 超标场景：总线轮询翻倍到 2.13 s（算例 4）
    a1.barh(-1, 0.3, left=0, height=0.42, color=C1, edgecolor="white", zorder=3)
    a1.barh(-1, 2.13, left=0.3, height=0.42, color=C4, edgecolor="white", zorder=3)
    a1.barh(-1, 0.2, left=2.43, height=0.42, color=C5, edgecolor="white", zorder=3)
    a1.barh(-1, 0.5, left=2.63, height=0.42, color=C2, edgecolor="white", zorder=3)
    a1.text(1.36, -1, "128 防区单总线轮询 2.13 s → 超标", fontsize=7.8,
            color="white", weight="bold", ha="center", va="center", zorder=4)
    a1.axvline(2.0, color=C4, lw=2.0, ls="--", zorder=5)
    a1.text(2.02, 0.72, "2 s 红线", fontsize=8.4, color=C4, weight="bold")
    a1.set_xlim(0, 3.3)
    a1.set_ylim(-1.7, 1.0)
    a1.set_yticks([0, -1])
    a1.set_yticklabels(["达标 1.8", "超标 3.1"], fontsize=8.0, color=INK)
    a1.set_xlabel("端到端响应时间 (s)", fontsize=8.6, color=INK)
    # 结论框（框 1.50~2.80）
    box(ax, lx, 1.50, lw, 1.30, "#FFF1EE", C4, lw=1.8)
    txt(ax, lx + lw / 2, 2.48, "四段预算要相加验算，总线轮询是隐形瓶颈",
        size=8.8, weight="bold", color=C4)
    txt(ax, lx + lw / 2, 2.10, "128 防区单总线一轮 2.13 s，超 2 s 响应红线",
        size=7.9, color=INK)
    txt(ax, lx + lw / 2, 1.76, "拆成 4 条总线或提到 19200 bps，把轮询压进预算",
        size=7.5, color=MUTED)

    rx, rw = 7.15, 5.45
    txt(ax, rx + rw / 2, 6.62, "② 事件记录容量分级（算例 8）",
        size=10.0, weight="bold", color=C5)
    a2 = fig.add_axes([rx / W, 3.35 / H, rw / W, 2.85 / H])
    style_axis(a2)
    levels = ["2 级", "3 级", "4 级"]
    caps = [250, 500, 1000]
    bars = a2.bar(levels, caps, width=0.48, color=[C3, C1, C2], zorder=3)
    # 30 d 需求线：日均 16 条 × 30 = 480 条
    a2.axhline(480, color=C4, lw=2.0, ls="--", zorder=4)
    a2.text(0.05, 510, "30 d 需求 480 条", fontsize=8.4, color=C4, weight="bold")
    for b, cap in zip(bars, caps):
        a2.text(b.get_x() + b.get_width() / 2, cap + 28, str(cap),
                fontsize=8.4, color=INK, weight="bold", ha="center")
    # 含误报的最坏日均（36 条/天）需求线
    a2.axhline(1080, color=C3, lw=1.4, ls=":", zorder=4)
    a2.text(0.05, 1105, "含误报 1080 条", fontsize=7.8, color=C3, weight="bold")
    a2.set_ylim(0, 1250)
    a2.set_ylabel("记录容量 (条)", fontsize=8.6, color=INK)
    # 结论框（框 1.50~2.80）
    box(ax, rx, 1.50, rw, 1.30, "#F5F3FF", C5, lw=1.8)
    txt(ax, rx + rw / 2, 2.48, "2 级不够 30 d，3 级勉强，4 级有量",
        size=8.5, weight="bold", color=C5)
    txt(ax, rx + rw / 2, 2.10, "按含误报的最坏日均算，3 级只够 13 天",
        size=7.8, color=INK)
    txt(ax, rx + rw / 2, 1.76, "记录还须掉电不丢、不可更改，才能当审计证据",
        size=7.5, color=MUTED)

    footer(ax, "注：四段时长、轮询帧长、日均事件数为工程基准/演示估算（算例 3/4/8）；实际以产品检验报告与现场实测为准。")
    fig.savefig(os.path.join(OUT, "response-timeline.png"), dpi=140, facecolor=BG)
    plt.close(fig)


# ============================================================
# 图 3：六类场景共用骨架
# ============================================================
def fig3():
    fig, ax = newfig()
    title(ax, "图 3  六类典型应用场景",
          "前端探测器 → 防区接入 → 主控状态机 → 本地响应与远程上报；每类标注重点防区与关键约束")

    # 链路说明行放在副标题(y=7.6)下方 y=7.18；卡片顶边须低于它
    txt(ax, W / 2, 7.18,
        "探测器信号  →  EOL 四态监督  →  布撤防状态机  →  警号/联动  →  接警中心（双链路）",
        size=8.8, color=C5, weight="bold")

    # 2 行 × 3 列场景卡片（高 2.20）
    # 第一行 y=4.68 → 顶边 6.88，与说明行留 0.30；
    # 第二行 y=2.08 → 顶边 4.28，与第一行底 4.68 留 0.40 间隔。
    scenes = [
        (0.55, 4.68, "金融营业网点", ["柜台紧急按钮 24 h", "胁迫码静默报警", "网络+4G 双链路"], C4, "#FFF1EE"),
        (4.85, 4.68, "商业综合体", ["分区布撤防时序", "与视频/门禁联动", "夜间布防白天撤"], C1, "#EFF6FF"),
        (9.15, 4.68, "厂房与园区周界", ["1600 m 切 8 防区", "16 对对射覆盖", "总线轮询要算"], C3, "#FFF7ED"),
        (0.55, 2.08, "数据中心机房", ["无人值守 24 h 布防", "动环/门禁联动", "防拆与故障优先"], C5, "#F5F3FF"),
        (4.85, 2.08, "住宅小区", ["周界+单元门口", "GB/T 21741 要求", "无线改造管电池"], C2, "#ECFDF5"),
        (9.15, 2.08, "博物馆重点部位", ["4 级安全等级", "替换监测 10 s", "记录 1000 条审计"], C4, "#FFF1EE"),
    ]
    for x, y, name, items, c, fill in scenes:
        box(ax, x, y, 3.55, 2.20, fill, c, lw=1.8)
        txt(ax, x + 1.78, y + 1.82, name, size=10.2, weight="bold", color=c)
        for i, it in enumerate(items):
            txt(ax, x + 0.22, y + 1.30 - i * 0.42, it, size=8.2, color=INK, ha="left")

    footer(ax, "注：24 h 防区不受布撤防影响、紧急报警不可撤防且自锁；报警后必须手动复位（GB 50394 5.2.3，算例 5）。")
    fig.savefig(os.path.join(OUT, "scene-topology.png"), dpi=140, facecolor=BG)
    plt.close(fig)


if __name__ == "__main__":
    fig1()
    fig2()
    fig3()
    print("3 figures saved to:", OUT)
