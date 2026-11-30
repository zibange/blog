# -*- coding: utf-8 -*-
"""LoRaWAN物联网关产品综述 —— 四张矢量示意图

图序严格按正文出现顺序：
  图1 arch-system      系统架构（终端→网关→回传→服务器）+ 三种组网形态（1.4）
  图2 link-budget-sf   链路预算瀑布（左）+ SF 灵敏度/速率/空中时间三方权衡（右）（算例 1/2/3/4）
  图3 capacity-aloha   ALOHA 吞吐曲线+8通道并发（左）+ 电池寿命阶梯（右）（算例 5/6/8/9）
  图4 scene-topology   六类场景共用骨架（五）

配色、坐标系用法沿用成熟模板（见 content-factory §7.3）：
  - newfig() 把整幅画布当成一个 axes（数据坐标 0~W, 0~H）；
  - footer() 单独开一个 add_axes（用图幅比例），不与绘图区混用 tight 裁剪；
  - 嵌入式柱状图用 fig.add_axes([left,bottom,width,height])（图幅比例定位）；
  - 全局字体 Microsoft YaHei；戒用 ↔ / ✓ / ≪ 等无字形字符（用文字/箭头代替）。

Python 教学要点（本脚本刻意写清楚，方便当教学材料）：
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
import matplotlib
matplotlib.use("Agg")  # 必须在 import pyplot 之前设置后端
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Ellipse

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
C1 = "#1F6FEB"   # 主蓝（终端 / 上行）
C2 = "#0E9F6E"   # 绿（收到 / 容量充足 / 低 SF）
C3 = "#E8833A"   # 橙（空中时间 / 损耗 / 权衡）
C4 = "#C2410C"   # 深橙（红线 / 告警 / 超标）
C5 = "#7C3AED"   # 紫（扩频 / 网关 / 服务器）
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
        txt(ax, W / 2, H - 1.00, sub, size=8.6, color=MUTED, ha="center")


def footer(ax, s):
    """底部说明条：单独开一个 axes（图幅比例），避免与绘图区坐标系混用。"""
    ax2 = ax.figure.add_axes([0.055, 0.018, 0.89, 0.052], zorder=1)
    ax2.set_xlim(0, 1)
    ax2.set_ylim(0, 1)
    ax2.axis("off")
    p = FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0,rounding_size=0.16",
                       linewidth=1.0, edgecolor=GRID, facecolor="#F6F8FA", zorder=1)
    ax2.add_patch(p)
    ax2.text(0.5, 0.5, s, fontsize=7.3, color=MUTED, ha="center", va="center",
             fontfamily="Microsoft YaHei", zorder=3)


def arrow(ax, x1, y1, x2, y2, color=MUTED, lw=1.5, ls="-", ms="-|>", zorder=4):
    """带箭头连线：ms 是 arrowstyle，mutation_scale 控制箭头大小。"""
    a = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=ms, mutation_scale=11,
                        linewidth=lw, color=color, linestyle=ls,
                        connectionstyle="arc3,rad=0.0", zorder=zorder,
                        shrinkA=0, shrinkB=0)
    ax.add_patch(a)
    return a


# ============================================================
# 图 1：系统架构 + 三种组网形态
# ============================================================
def fig1():
    fig, ax = newfig()
    title(ax, "图 1  LoRaWAN 系统架构 + 三种组网形态",
          "分散终端经 LoRa 上行汇聚到网关 8 路解调前端，再经 IP 回传到网络服务器；下方对比单网关/多网关/级联")

    # --- 上半部：主通道（自左向右五个节点）---
    # 节点框顶边 = ny + 1.15，需低于副标题(y=7.6)留出间距，故 ny 取 5.95
    ny = 5.95
    nodes = [
        (0.45, 2.05, "分散终端", "水表/烟感/传感器\n电池·Class A", C1, "#EFF6FF"),
        (2.95, 2.05, "LoRa 上行", "470~510 MHz\nCSS·SF7~12", C3, "#FFF7ED"),
        (5.45, 2.05, "网关 8 路解调", "SX1301 并行\n去重·透明回传", C5, "#F5F3FF"),
        (7.95, 2.05, "IP 回传", "以太网/4G\nUDP/MQTT", C1, "#EFF6FF"),
        (10.45, 2.30, "网络服务器", "解密·ADR\n下发 ACK", C2, "#ECFDF5"),
    ]
    for x, w, name, desc, c, fill in nodes:
        box(ax, x, ny, w, 1.15, fill, c, lw=1.8)
        txt(ax, x + w / 2, ny + 0.78, name, size=10.0, weight="bold", color=c)
        txt(ax, x + w / 2, ny + 0.32, desc, size=7.6, color=INK)
    # 节点间箭头
    for x1, x2 in [(2.50, 2.95), (5.00, 5.45), (7.50, 7.95), (10.00, 10.45)]:
        arrow(ax, x1, ny + 0.58, x2, ny + 0.58, color=C5, lw=1.6)

    # --- 下半部：三种组网形态（三列）---
    base = 3.15
    txt(ax, W / 2, base + 2.35, "三种组网形态", size=11.0, weight="bold", color=INK)
    forms = [
        (0.55, "单网关星型", ["一座网关覆盖全区", "最简、成本最低", "网关单点即全区断联"], C1, "#EFF6FF"),
        (4.85, "多网关宏分集", ["重叠覆盖同帧多收", "服务器去重提送达率", "需 N 倍回传冗余"], C5, "#F5F3FF"),
        (9.15, "回传级联", ["偏远网关经 4G 回传", "无有线处灵活部署", "回传是新的单点"], C3, "#FFF7ED"),
    ]
    for x, name, items, c, fill in forms:
        box(ax, x, base, 3.55, 2.05, fill, c, lw=1.8)
        txt(ax, x + 1.78, base + 1.68, name, size=10.0, weight="bold", color=c)
        for i, it in enumerate(items):
            txt(ax, x + 0.22, base + 1.18 - i * 0.42, it, size=8.2, color=INK, ha="left")

    footer(ax, "注：网关只做射频汇聚与透明回传，不解析业务；合规场景按工信部 2019 年第 52 号公告执行（算例 2/第 3.6 节）。")
    fig.savefig(os.path.join(OUT, "arch-system.png"), dpi=140, facecolor=BG)
    plt.close(fig)


# ============================================================
# 图 2：链路预算瀑布（左）+ SF 三方权衡（右）
# ============================================================
def fig2():
    fig, ax = newfig()
    title(ax, "图 2  链路预算瀑布 + SF 三方权衡",
          "左：发射功率加增益、扣损耗，落到灵敏度门限（算例 1/2）；右：SF 提升灵敏度但拉长空中时间（算例 3/4）")

    # --- 左侧：链路预算瀑布分解（五段框）---
    lx, lw = 0.55, 6.05
    txt(ax, lx + lw / 2, 6.62, "① 链路预算瀑布（算例 1/2，单位 dBm/dB）",
        size=10.0, weight="bold", color=C4)
    steps = [
        ("终端发射功率 P_t", "17 dBm（50 mW 档）", C1, 5.62),
        ("两端天线增益", "+2 dBi +2 dBi", C5, 4.72),
        ("自由空间损耗", "-85.9 dB（1 km@470M）", C3, 3.82),
        ("穿透 + 衰落扣除", "-12x3 -15 -10 dB", C4, 2.92),
    ]
    for name, val, c, yy in steps:
        box(ax, lx, yy, lw, 0.78, "#F6F8FA", c, lw=1.5)
        txt(ax, lx + 0.18, yy + 0.39, name, size=9.2, weight="bold", color=c, ha="left")
        txt(ax, lx + lw - 0.18, yy + 0.39, val, size=8.6, weight="bold", color=INK, ha="right")
        if yy > 3.0:
            arrow(ax, lx + lw / 2, yy - 0.02, lx + lw / 2, yy - 0.88, color=c, lw=1.2)
    box(ax, lx, 1.55, lw, 1.05, "#ECFDF5", C2, lw=1.8)
    txt(ax, lx + lw / 2, 2.24, "LB = 17+2+2-(-137) = 158 dB（账面）",
        size=9.0, weight="bold", color=C2)
    txt(ax, lx + lw / 2, 1.86, "城区扣穿透后稳定覆盖 1~3 km，开阔地 5~10 km",
        size=7.9, color=INK)

    # --- 右侧：SF 三方权衡（矢量表格，避免嵌入式坐标混用）---
    rx, rw = 7.15, 5.45
    txt(ax, rx + rw / 2, 6.62, "② SF 三方权衡（算例 3/4，125 kHz）",
        size=10.0, weight="bold", color=C5)
    # 表头
    # ★ 布局修复：原版 SF12 行(框 3.71~4.33)与结论框(顶 4.33)重叠、文字穿框。
    #   现将表格整体上移、行距收紧到 0.65，结论框下移到 2.70 起、处理增益框再下移，
    #   使 SF12 行底(4.00)与结论框顶(3.85)留出 0.15 间隙。
    cols = [("SF", rx + 0.45), ("速率 bps", rx + 2.05), ("灵敏度", rx + 3.55), ("ToA 倍数", rx + 4.80)]
    for name, cx in cols:
        txt(ax, cx, 6.15, name, size=8.8, weight="bold", color=MUTED)
    rows = [
        ("SF7", "5470", "约 -125", "1x", C2),
        ("SF9", "1760", "约 -131", "约 4x", C3),
        ("SF12", "250", "约 -140~-148", "约 18x", C4),
    ]
    for i, (sf, rate, sens, toa, c) in enumerate(rows):
        yy = 5.60 - i * 0.65
        box(ax, rx, yy - 0.30, rw, 0.62, "#F6F8FA", c, lw=1.3, r=0.06)
        txt(ax, rx + 0.45, yy, sf, size=9.2, weight="bold", color=c)
        txt(ax, rx + 2.05, yy, rate, size=8.8, color=INK)
        txt(ax, rx + 3.55, yy, sens, size=8.6, color=INK)
        txt(ax, rx + 4.80, yy, toa, size=8.8, weight="bold", color=c)
    # 结论框：SF12 逼近 1 s 红线（框 2.70~3.85）
    box(ax, rx, 2.70, rw, 1.15, "#FFF1EE", C4, lw=1.8)
    txt(ax, rx + rw / 2, 3.58, "SF 每 +1 级：灵敏度 +3 dB、速率减半",
        size=8.8, weight="bold", color=C4)
    txt(ax, rx + rw / 2, 3.23, "SF12 传 20 B 约 743 ms，逼近 52 号文 1 s 上限",
        size=8.0, color=INK)
    txt(ax, rx + rw / 2, 2.92, "高 SF 保链路，却占用信道 18 倍、压低全网容量",
        size=7.6, color=MUTED)
    # 处理增益提示框（框 1.60~2.40）
    box(ax, rx, 1.60, rw, 0.80, "#F5F3FF", C5, lw=1.4)
    txt(ax, rx + rw / 2, 2.00, "处理增益 G ≈ 3·SF dB，SF12 可在 SNR -20 dB 解调（算例 7）",
        size=8.0, color=C5, weight="bold")

    footer(ax, "注：灵敏度与 ToA 为厂商口径/工程估算（算例 3/4/7），实际以芯片 datasheet 与现场空中时间测试为准。")
    fig.savefig(os.path.join(OUT, "link-budget-sf.png"), dpi=140, facecolor=BG)
    plt.close(fig)


# ============================================================
# 图 3：ALOHA 曲线 + 8 通道并发（左）+ 电池寿命阶梯（右）
# ============================================================
def fig3():
    fig, ax = newfig()
    title(ax, "图 3  ALOHA 容量 + 电池寿命阶梯",
          "左：纯 ALOHA 吞吐峰值约 18.4%、8 通道并发容量（算例 5/6）；右：发包频次与 SF 决定续航（算例 8/9）")

    # --- 左侧：嵌入式 ALOHA 曲线（图幅比例定位）---
    lx, lw = 0.55, 6.05
    txt(ax, lx + lw / 2, 6.62, "① ALOHA 吞吐 S=G·exp(-2G)（算例 5）",
        size=10.0, weight="bold", color=C4)
    # axes 底部抬到 3.35 给 x 轴标签腾位，高度缩到 2.85
    a = fig.add_axes([lx / W, 3.35 / H, lw / W, 2.85 / H])
    a.set_facecolor("#FFFFFF")
    import numpy as np
    g = np.linspace(0, 1.5, 200)
    s = g * np.exp(-2 * g)
    a.plot(g, s, color=C4, lw=2.2, zorder=3)
    peak_g, peak_s = 0.5, 0.5 * np.exp(-1)
    a.plot([peak_g], [peak_s], "o", color=C4, ms=7, zorder=5)
    a.annotate("峰值 18.4%", xy=(peak_g, peak_s), xytext=(0.72, 0.20),
               fontsize=8.6, color=C4, weight="bold",
               arrowprops=dict(arrowstyle="->", color=C4, lw=1.2))
    a.axvline(peak_g, color=C1, lw=1.2, ls="--", zorder=2)
    a.set_xlim(0, 1.5)
    a.set_ylim(0, 0.24)
    a.set_xlabel("offered load G", fontsize=8.6, color=INK)
    a.set_ylabel("normalized S", fontsize=8.6, color=INK)
    a.grid(True, color=GRID, lw=0.8, alpha=0.9, zorder=0)
    for sp in a.spines.values():
        sp.set_color(GRID)
    a.tick_params(axis="both", labelsize=8.0, colors=MUTED)
    # 并发容量结论框（数据坐标，在嵌入式 axes 下方）
    # ★ 布局修复：原版框顶(3.10)压住 ALOHA 图的 x 轴标签(y≈3.1)，下移到 1.55 起、顶 2.80。
    box(ax, lx, 1.55, lw, 1.25, "#ECFDF5", C2, lw=1.8)
    txt(ax, lx + lw / 2, 2.50, "R_gw = 8 x (1/ToA) x 0.3（算例 6）",
        size=9.0, weight="bold", color=C2)
    txt(ax, lx + lw / 2, 2.15, "SF9：约 16.2 包/s → 15 min 上报可接约 1.4 万节点",
        size=7.8, color=INK)
    txt(ax, lx + lw / 2, 1.85, "SF12：约 3.2 包/s → 工程仅千级；ADR 降 SF 提一个数量级",
        size=7.4, color=MUTED)

    # --- 右侧：电池寿命阶梯（矢量框，避免第二嵌入式坐标）---
    rx, rw = 7.15, 5.45
    txt(ax, rx + rw / 2, 6.62, "② 电池寿命阶梯（算例 8，5000 mAh）",
        size=10.0, weight="bold", color=C5)
    # ★ 布局修复：原版最后一条(Class C)底边压住下方结论框，四行整体上移并按 0.82 收紧行距，
    #   最后一条底边 yy-0.20 = (5.35-3*0.82)-0.20 = 2.69，高于结论框顶 2.65。
    bars = [
        ("每天 4 发 · SF9", 0.90, "#ECFDF5", C2, "约 8 年（自放电限）"),
        ("每天 4 发 · SF12", 0.68, "#F5F3FF", C5, "约 5 年"),
        ("每 30 min · SF7", 0.98, "#EFF6FF", C1, "5~10 年"),
        ("Class C 常听", 0.14, "#FFF1EE", C4, "数天~数月"),
    ]
    for i, (name, frac, fill, c, note) in enumerate(bars):
        yy = 5.35 - i * 0.82
        # 标签
        txt(ax, rx + 0.02, yy + 0.18, name, size=8.4, color=INK, ha="left", weight="bold")
        # 条
        box(ax, rx + 0.02, yy - 0.20, (rw - 0.10) * frac, 0.34, fill, c, lw=1.3, r=0.05)
        # 注记放条右侧，避免压字
        txt(ax, rx + rw - 0.05, yy + 0.18, note, size=7.8, color=c, ha="right", weight="bold")
    box(ax, rx, 1.72, rw, 0.92, "#F6F8FA", CGREY, lw=1.3)
    txt(ax, rx + rw / 2, 2.18, "续航由休眠电流与自放电主导，非发射功率",
        size=8.2, color=INK, weight="bold")

    footer(ax, "注：ALOHA 峰值、8 通道容量与电池寿命为工程基准/演示估算（算例 5/6/8），实际以现场并发测试与电池规格为准。")
    fig.savefig(os.path.join(OUT, "capacity-aloha.png"), dpi=140, facecolor=BG)
    plt.close(fig)


# ============================================================
# 图 4：六类场景共用骨架
# ============================================================
def fig4():
    fig, ax = newfig()
    title(ax, "图 4  六类典型应用场景",
          "感知末梢经 LoRa 上行 → 网关汇聚 → IP 回传 → 网络服务器 → 应用层；每类标注上报周期与关键约束")

    # 链路说明行放在副标题(y=7.6)下方 y=7.18；卡片顶边须低于它，避免盖住标题区
    txt(ax, W / 2, 7.18,
        "表计/烟感/传感器  →  LoRa 上行  →  网关汇聚  →  IP 回传  →  网络服务器  →  应用",
        size=9.0, color=C5, weight="bold")

    # 2 行 × 3 列场景卡片（高 2.20）
    # ★ 布局修复：原版第一行顶边 7.05 与说明行 7.18 贴太近、说明行压在卡片顶边上；
    #   两行整体下移 0.17（第一行 y=4.68 → 顶边 6.88，与说明行留 0.30），
    #   第二行 y=2.08 → 顶边 4.28，与第一行底 4.68 留 0.40 间隔。
    scenes = [
        (0.55, 4.68, "智慧抄表", ["每日 1~4 报·Class A", "金属表箱穿透难", "公用计量合规"], C1, "#EFF6FF"),
        (4.85, 4.68, "烟感 / 环境", ["低频上报+告警优先", "告警帧避碰撞", "RX 窗口需精准"], C4, "#FFF1EE"),
        (9.15, 4.68, "智慧农业", ["开阔地·SF7~9", "每 30 min 一报", "续航优先"], C2, "#ECFDF5"),
        (0.55, 2.08, "智能路灯", ["Class B 可预测下行", "群控指令下发", "需网关下行能力"], C5, "#F5F3FF"),
        (4.85, 2.08, "资产 / 井盖", ["事件驱动上报", "突发并发留余量", "防 ALOHA 峰值"], C3, "#FFF7ED"),
        (9.15, 2.08, "工业状态监测", ["金属遮挡·多网关", "低 SF 规划", "送达率 ≥99.5%"], C5, "#F5F3FF"),
    ]
    for x, y, name, items, c, fill in scenes:
        box(ax, x, y, 3.55, 2.20, fill, c, lw=1.8)
        txt(ax, x + 1.78, y + 1.82, name, size=10.2, weight="bold", color=c)
        for i, it in enumerate(items):
            txt(ax, x + 0.22, y + 1.30 - i * 0.42, it, size=8.2, color=INK, ha="left")

    footer(ax, "注：非公用计量场景（如停车/资产追踪/城域网）须 SRRC 型号核准，不能套用 52 号公告微功率免许可条款（第 3.6 节）。")
    fig.savefig(os.path.join(OUT, "scene-topology.png"), dpi=140, facecolor=BG)
    plt.close(fig)


if __name__ == "__main__":
    fig1()
    fig2()
    fig3()
    fig4()
    print("4 figures saved to:", OUT)
