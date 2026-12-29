# -*- coding: utf-8 -*-
"""PoE 交换机产品综述 —— 三张矢量示意图（可复现脚本）

图序严格按正文出现顺序：
  图1 arch-system     系统架构：AC/UPS 与上联 -> PSE 供电与转发引擎 -> 受电 PD 终端（1.4）
  图2 power-budget    四档 PSE/PD 功率阶梯与 100 m 压降/欠压对照（2.3）
  图3 scene-topology  五类典型场景「痛点 -> 配置 -> 价值」骨架（五）

布局纪律（见 content-factory §7.3 配图避坑清单）：
  - 全画布只用一个 axes（数据坐标 0~W, 0~H），不混用 add_axes 的比例坐标；
  - savefig 不加 bbox_inches="tight"，避免裁剪错位；
  - 框宽按最长一行字数反推（字号 9.0 时 1 个中文字约占 0.12 数据单位）；
  - 先定区块 top/bottom 与间距（>=0.30），再分配块内行位；
  - 全局字体 Microsoft YaHei，戒用无字形符号（↔ / ✓ / ₂ / ≪），温度写 °C。

Python 教学要点：
  - matplotlib.use("Agg")：无界面后端，必须在 import pyplot 之前调用；
  - os.path.dirname(os.path.abspath(__file__))：用 __file__ 定位脚本目录，
    保证从任意工作目录执行都能把图片写到同一位置；
  - zip(labels, values, xs)：把多组等长序列逐项配对，画柱状图时最清晰；
  - FancyBboxPatch / FancyArrowPatch：分别用于圆角框与带箭头连线；
  - path_effects.withStroke：给压在色块或虚线上的文字加白色描边，保证可读；
  - 列表推导式与 enumerate 配合，避免手写重复坐标。
"""
import os
import matplotlib

matplotlib.use("Agg")  # 无界面后端：必须在 import pyplot 之前设置
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import matplotlib.patheffects as pe

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False

OUT = os.path.dirname(os.path.abspath(__file__))
W, H = 13.2, 8.6

# ---- 浅色主题配色 ----
BG = "#FFFFFF"
INK = "#1F2933"
MUTED = "#5A6570"
GRID = "#E3E8EE"
C1 = "#1F6FEB"   # 主蓝（数据 / 供电上行）
C2 = "#0E9F6E"   # 绿（达标 / PD 可用）
C3 = "#E8833A"   # 橙（线损 / 压降 / 预算）
C4 = "#C2410C"   # 深橙（红线 / 禁用边界）
C5 = "#7C3AED"   # 紫（PSE 引擎 / 分级）
CGREY = "#CBD2D9"
LIGHT1 = "#EFF6FF"
LIGHT2 = "#ECFDF5"
LIGHT3 = "#FFF7ED"
LIGHT4 = "#FEF2F2"
LIGHT5 = "#F5F3FF"


def newfig():
    """整幅画布当成一个坐标轴：数据坐标 0~W / 0~H，隐藏刻度与轴线。"""
    fig = plt.figure(figsize=(W / 1.32, H / 1.32), dpi=140, facecolor=BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")
    return fig, ax


def box(ax, x, y, w, h, fc, ec, lw=1.4, r=0.16, alpha=1.0, ls="-"):
    """画一个圆角框：fc 填充色、ec 边框色、lw 线宽、ls 线型。"""
    p = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0,rounding_size={r}",
        linewidth=lw, edgecolor=ec, facecolor=fc,
        alpha=alpha, linestyle=ls, zorder=2,
    )
    ax.add_patch(p)
    return p


def txt(ax, x, y, s, size=9.0, color=INK, weight="normal",
        ha="center", va="center", zorder=6, stroke=False):
    """统一字体与字号的文本绘制函数；stroke=True 时加白描边防压线。"""
    t = ax.text(x, y, s, fontsize=size, color=color, weight=weight,
                ha=ha, va=va, zorder=zorder, fontfamily="Microsoft YaHei")
    if stroke:
        t.set_path_effects([pe.withStroke(linewidth=3.0, foreground="white")])
    return t


def arrow(ax, x1, y1, x2, y2, color=C1, lw=1.6, ls="-"):
    """画一条带箭头的连线；ls='--' 表示虚线（用于边界/禁用链路）。"""
    p = FancyArrowPatch(
        (x1, y1), (x2, y2), arrowstyle="-|>",
        mutation_scale=13, linewidth=lw, color=color,
        connectionstyle="arc3,rad=0", zorder=5, linestyle=ls,
    )
    ax.add_patch(p)
    return p


def header(ax, title, sub=None):
    """图标题 y=8.08、副标题 y=7.52；主体内容顶边控制在 7.22 以下。"""
    txt(ax, W / 2, H - 0.52, title, size=14.0, weight="bold")
    if sub:
        txt(ax, W / 2, H - 1.08, sub, size=9.0, color=MUTED)


def footer(ax, s):
    """底部图注来源条：分隔线 y=0.72，文字 y=0.35，主体不低于 0.95。"""
    ax.plot([0.4, W - 0.4], [0.72, 0.72], color=GRID, lw=1.0, zorder=1)
    txt(ax, 0.4, 0.35, s, size=8.0, color=MUTED, ha="left", va="center")


def save(fig, name):
    """固定比例保存（不加 bbox_inches='tight'，避免坐标系错位）。"""
    path = os.path.join(OUT, name)
    fig.savefig(path, facecolor=BG, dpi=140)
    plt.close(fig)
    print("saved:", path)


# ============================================================
# 图1：系统架构 —— 供电输入与上联 / PSE 引擎 / 受电终端
# ============================================================
def fig1_arch():
    fig, ax = newfig()
    header(ax, "图 1  PoE 交换机系统架构",
           "单根 Cat6 双绞线同传数据与 44~57 V 直流：先握手再上电，整机预算与单口上限双约束")

    # ---- 三列标题（y=7.10，与副标题 y=7.52 留 0.42，首行框顶 <=6.80）----
    txt(ax, 2.05, 7.10, "供电侧与网络侧", size=10.8, weight="bold", color=C1)
    txt(ax, 6.55, 7.10, "PoE 交换机（PSE 本体）", size=10.8, weight="bold", color=C5)
    txt(ax, 10.95, 7.10, "受电侧（PD 终端）", size=10.8, weight="bold", color=C2)

    # 左列四个框（x=0.35, w=3.40；字号 9.0 时每行 <=24 字）
    left = [
        (5.88, "AC 220 V / UPS 输入", "整机电源与 N+1 冗余", LIGHT1, C1),
        (4.62, "上联：SFP 光口 / 千兆电口", "背板线速与缓存独立核算", LIGHT1, C1),
        (3.36, "非标被动 PoE（24/48 V）", "无探测常开供电，禁止混接", LIGHT4, C4),
        (2.10, "规范与验收边界", "GB 50311 / GB/T 50312", LIGHT3, C3),
    ]
    for y, t1, t2, fc, ec in left:
        box(ax, 0.35, y, 3.40, 0.92, fc, ec)
        txt(ax, 2.05, y + 0.60, t1, size=9.3, weight="bold", color=ec)
        txt(ax, 2.05, y + 0.28, t2, size=8.3, color=MUTED)

    # 中部外层大框与四个内部阶段
    box(ax, 4.25, 1.92, 4.65, 4.88, "#FAFAFC", C5, lw=1.7)
    txt(ax, 6.57, 6.48, "PSE 供电与交换转发引擎", size=10.6, weight="bold", color=C5)
    stages = [
        (5.35, "① 检测 25 kΩ 签名 + ② 分级 Class 0~8", "2.8~10 V / 15.5~20.5 V 受限探测", LIGHT5, C5),
        (4.22, "③ 功率分配引擎（预算池 + GuardBand）", "静态分级预留 / LLDP 动态申报", LIGHT3, C3),
        (3.09, "④ 限流 · MPS 维持 · 过载优先级", "Critical / High / Low 三级策略", LIGHT5, C5),
        (1.96, "交换转发引擎（VLAN · QoS · 缓存）", "与供电协商相互独立", LIGHT1, C1),
    ]
    for y, t1, t2, fc, ec in stages:
        box(ax, 4.50, y, 4.15, 0.90, fc, ec, lw=1.2)
        txt(ax, 6.57, y + 0.58, t1, size=8.9, weight="bold", color=ec)
        txt(ax, 6.57, y + 0.26, t2, size=8.1, color=MUTED)

    # 右列四个框（x=9.40, w=3.45）
    right = [
        (5.88, "Cat6 23 AWG 纯铜", "信道 <=100 m / 8 芯全通", LIGHT2, C2),
        (4.62, "枪机 · IP 电话 · 读卡器", "802.3af：PD 12.95 W", LIGHT2, C2),
        (3.36, "红外球机 · 面板 AP", "802.3at：PD 25.5 W", LIGHT2, C2),
        (2.10, "重型球机 · Wi-Fi 7 · 小基站", "802.3bt：PD 51 / 71.3 W", LIGHT2, C2),
    ]
    for y, t1, t2, fc, ec in right:
        box(ax, 9.40, y, 3.45, 0.92, fc, ec)
        txt(ax, 11.12, y + 0.60, t1, size=9.1, weight="bold", color=ec)
        txt(ax, 11.12, y + 0.28, t2, size=8.3, color=MUTED)

    # ---- 连线：全部走水平通道，不穿框 ----
    arrow(ax, 3.78, 6.34, 4.48, 6.34, color=C1)      # AC/UPS -> 引擎顶
    arrow(ax, 3.78, 5.08, 4.48, 5.08, color=C1)      # 上联 -> 转发引擎
    arrow(ax, 8.92, 5.80, 9.38, 5.80, color=C2)      # 引擎 -> Cat6 线缆
    arrow(ax, 8.92, 4.77, 9.38, 4.77, color=C2)      # 引擎 -> af PD
    arrow(ax, 8.92, 3.54, 9.38, 3.54, color=C2)      # 引擎 -> at PD
    arrow(ax, 8.92, 2.34, 9.38, 2.34, color=C2)      # 引擎 -> bt PD
    # 非标被动 PoE：红色虚线只到「禁止混接」终止，不接进标准引擎
    arrow(ax, 3.78, 3.82, 4.15, 3.82, color=C4, ls="--")
    txt(ax, 3.98, 4.08, "禁止", size=8.0, color=C4, weight="bold", stroke=True)

    # ---- 底部结论条 ----
    box(ax, 0.35, 0.98, 12.50, 0.72, LIGHT3, C3, lw=1.2)
    txt(ax, 6.60, 1.34,
        "关键口径：PSE 输出（15.4 / 30 / 60 / 90 W）不等于 PD 到手（12.95 / 25.5 / 51 / 71.3 W）· 差额为 100 m 信道线损预算",
        size=9.2, weight="bold", color=C4)

    footer(ax, "依据：IEEE 802.3af-2003 Clause 33 / 802.3at-2009 / 802.3bt-2018 Clause 145；GB 50311-2016。示意图，非实物。")
    save(fig, "arch-system.png")


# ============================================================
# 图2：四档 PSE/PD 功率阶梯 + 100 m 压降对照
# ============================================================
def fig2_power_budget():
    fig, ax = newfig()
    header(ax, "图 2  四档 PoE 功率口径与 100 m 信道压降",
           "橙帽是标准预留的线损预算；铜包铝线缆在 802.3at 满负载下会直接跌破 PD 最低电压")

    # ---- 左面板：分组柱状图（x 0.65~7.35, y 1.75~5.95）----
    txt(ax, 4.00, 6.88, "PSE 输出 vs PD 保证可用功率（W）", size=10.6, weight="bold", color=C1)
    # 图例：显式靠左摆放，避开最右 Type 4 柱顶的线损标注（x=6.55）
    box(ax, 0.70, 6.30, 0.26, 0.22, C1, C1, lw=0.5, r=0.04)
    txt(ax, 1.05, 6.41, "PSE 输出", size=8.4, color=INK, ha="left")
    box(ax, 2.30, 6.30, 0.26, 0.22, C2, C2, lw=0.5, r=0.04)
    txt(ax, 2.65, 6.41, "PD 可用", size=8.4, color=INK, ha="left")
    box(ax, 3.80, 6.30, 0.26, 0.22, C3, C3, lw=0.5, r=0.04)
    txt(ax, 4.15, 6.41, "线损帽", size=8.4, color=INK, ha="left")

    # y0 抬到 2.35，为两行 x 轴标签（1.85~2.05）与底部结论框（顶 1.64）留出间隙
    y0 = 2.35
    scale = 0.040  # 90 W -> 3.60 单位，顶 5.95；线损标注 y=6.38 与图例 y=6.41 横向错开
    ax.plot([0.75, 7.40], [y0, y0], color=MUTED, lw=1.0, zorder=1)
    labels = ["802.3af\nType 1", "802.3at\nType 2", "802.3bt\nType 3", "802.3bt\nType 4"]
    pse = [15.4, 30.0, 60.0, 90.0]
    pd = [12.95, 25.5, 51.0, 71.3]
    xs = [1.45, 3.15, 4.85, 6.55]
    bw = 0.52
    for x, lp, vp, vd in zip(xs, labels, pse, pd):
        hp, hd = vp * scale, vd * scale
        ax.bar([x - bw / 2], [hp], width=bw, bottom=y0, color=C1, edgecolor="white", linewidth=0.8, zorder=3)
        ax.bar([x + bw / 2], [hd], width=bw, bottom=y0, color=C2, edgecolor="white", linewidth=0.8, zorder=3)
        # 线损帽：从 PD 顶到 PSE 顶
        ax.bar([x - bw / 2], [hp - hd], width=bw, bottom=y0 + hd, color=C3,
               edgecolor="white", linewidth=0.8, zorder=4)
        txt(ax, x - bw / 2, y0 + hp + 0.14, f"{vp:g}", size=8.2, color=C1, weight="bold")
        txt(ax, x + bw / 2, y0 + hd + 0.14, f"{vd:g}", size=8.2, color=C2, weight="bold")
        txt(ax, x, y0 - 0.28, lp, size=8.8, color=INK)
    # 线损数值标注（柱顶上方，白描边）
    for x, vp, vd in zip(xs, pse, pd):
        txt(ax, x, y0 + vp * scale + 0.44, f"线损 {vp - vd:.1f} W", size=8.0, color=C4, stroke=True)

    # 分隔竖线
    ax.plot([7.70, 7.70], [1.00, 7.05], color=GRID, lw=1.3, zorder=1)

    # ---- 右面板：100 m / 802.3at 压降条形对照（x 8.00~12.80）----
    txt(ax, 10.40, 6.88, "100 m / 802.3at（0.6 A）压降", size=10.4, weight="bold", color=C3)
    txt(ax, 10.40, 6.35, "允许压降上限 7.5 V（50 -> 42.5 V）", size=8.5, color=MUTED)

    bx0, bscale = 8.20, 0.32  # 11.7 V -> 3.74 单位，末端 11.94 < 12.80
    bys = [5.30, 4.20]
    names = ["Cat6 23 AWG 纯铜", "铜包铝 CCA（2.6 倍）"]
    drops = [4.5, 11.7]
    colors = [C2, C4]
    for y, name, d, c in zip(bys, names, drops, colors):
        txt(ax, bx0, y + 0.42, name, size=8.8, color=INK, ha="left", weight="bold")
        ax.barh([y], [d * bscale], left=bx0, height=0.36, color=c, edgecolor="white", linewidth=0.8, zorder=3)
        txt(ax, bx0 + d * bscale + 0.10, y, f"{d:.1f} V", size=8.6, color=c, ha="left", weight="bold")
    # 7.5 V 参考竖线 + legend 化标注（放在图顶部空白，不压柱）
    ax.plot([bx0 + 7.5 * bscale, bx0 + 7.5 * bscale], [3.85, 5.85],
            color=C4, lw=1.6, ls="--", zorder=5)
    txt(ax, bx0 + 7.5 * bscale, 6.02, "7.5 V 上限", size=8.2, color=C4, weight="bold", stroke=True)

    # 末端电压结论框（两行，底 1.85~3.45，与压降条底 4.02 留 0.57）
    box(ax, 8.05, 1.85, 4.45, 1.55, LIGHT2, C2, lw=1.2)
    txt(ax, 10.27, 3.08, "纯铜末端：45.5 V > 42.5 V（达标）", size=8.8, color=C2, weight="bold")
    txt(ax, 10.27, 2.62, "CCA 末端：38.3 V < 42.5 V（欠压）", size=8.8, color=C4, weight="bold")
    txt(ax, 10.27, 2.12, "线损 2.7 W vs 7.02 W；PD 反复重启", size=8.3, color=MUTED)

    # 底部通栏结论
    box(ax, 0.55, 0.98, 12.00, 0.66, LIGHT3, C3, lw=1.1)
    txt(ax, 6.55, 1.31,
        "温度与长度叠加：GB 50311-2016 表 3.7.8 UTP 在 40~60 °C 每升 1 °C 距离 -0.6%，铜阻同步上升",
        size=8.9, weight="bold", color=C4)

    footer(ax, "依据：IEEE 802.3af/at/bt 功率与电压窗口；GB 50311-2016 表 3.7.8。算例 1/3/4 演示估算，非实测。")
    save(fig, "power-budget.png")


# ============================================================
# 图3：五类典型场景「痛点 -> 配置 -> 价值」骨架
# ============================================================
def fig3_scene_topology():
    fig, ax = newfig()
    header(ax, "图 3  PoE 交换机五类典型场景拓扑",
           "所有场景共用一条底线：PD 功率口径 + 整机预算 + Cat6 纯铜 <=100 m + 永久链路认证")

    # 列标题（y=6.90，表头框顶 7.10，与副标题 7.52 留 0.42）
    cols = [(0.35, 2.00, "应用场景", C1),
            (2.55, 3.45, "现场痛点", C3),
            (6.20, 3.65, "推荐配置", C5),
            (10.05, 2.80, "交付价值", C2)]
    for x, w, title, c in cols:
        box(ax, x, 6.62, w, 0.46, "#F4F6F9", c, lw=1.1, r=0.10)
        txt(ax, x + w / 2, 6.85, title, size=9.8, weight="bold", color=c)

    rows = [
        ("园区 / 楼宇安防", "吊顶与立杆无插座，拉 220 V 需穿管配电", "24/48 口 at 网管型，分级核预算，Cat6 <=90 m", "弱电间集中 UPS 保电"),
        ("酒店 / 办公无线", "面板 AP 散布，逐个加插座破坏装修", "at/bt + LLDP 动态分配，Wi-Fi 6/7 落 bt 口", "扩容不受插座制约"),
        ("门禁 / 对讲 / 电话", "点位分散、断电即失效，常被接非标电源", "标准 af/at 口 + 高优先级 + UPS，隔离非标口", "与视频同网管同备电"),
        ("室外球机 / 立杆", "红外加热瞬时峰值大，感应雷沿网线回灌", "at/bt 高档口 + 4~6 kV 防雷 + 独立走线", "消除夜间重启与烧板"),
        ("既有网络改造", "原交换机非 PoE，无法整机更换", "标准 PoE 注入器补电，仍守 100 m 与 PD 口径", "不动拓扑、按需补电"),
    ]
    row_h = 0.88
    ys = [5.56, 4.56, 3.56, 2.56, 1.56]
    for y, (scene, pain, cfg, val) in zip(ys, rows):
        box(ax, 0.35, y, 2.00, row_h, LIGHT1, C1, lw=1.1)
        txt(ax, 1.35, y + row_h / 2, scene, size=9.2, weight="bold", color=C1)
        box(ax, 2.55, y, 3.45, row_h, LIGHT3, C3, lw=1.0)
        txt(ax, 4.27, y + row_h / 2, pain, size=8.7, color=INK, ha="center")
        box(ax, 6.20, y, 3.65, row_h, LIGHT5, C5, lw=1.0)
        txt(ax, 8.02, y + row_h / 2, cfg, size=8.7, color=INK, ha="center")
        box(ax, 10.05, y, 2.80, row_h, LIGHT2, C2, lw=1.1)
        txt(ax, 11.45, y + row_h / 2, val, size=8.9, weight="bold", color=C2)
        # 行内流程箭头：走列间隙，不穿框
        for xa, xb in [(2.38, 2.52), (6.03, 6.17), (9.88, 10.02)]:
            arrow(ax, xa, y + row_h / 2, xb, y + row_h / 2, color=MUTED, lw=1.1)

    # 底部红线提示条（y=0.98~1.42，最后一行底 1.56，留 0.14）
    box(ax, 0.35, 0.96, 12.50, 0.46, LIGHT4, C4, lw=1.1, r=0.10)
    txt(ax, 6.60, 1.19,
        "红线：超 100 m 必须中继或光电混合缆；非标被动 PoE 只用于厂家成套设备，禁止与标准口混插",
        size=8.8, weight="bold", color=C4)

    footer(ax, "依据：IEEE 802.3af/at/bt；GB 50311-2016；工程选型建议（演示估算，具体以机型手册为准）。示意图。")
    save(fig, "scene-topology.png")


if __name__ == "__main__":
    fig1_arch()
    fig2_power_budget()
    fig3_scene_topology()
