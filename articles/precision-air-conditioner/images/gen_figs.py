# -*- coding: utf-8 -*-
"""机房精密空调产品综述 —— 三张矢量示意图（可复现脚本）

图序严格按正文出现顺序：
  图1 arch-system     系统架构（冷源侧 -> 机组五段 -> 机房侧 + 动环监控）（1.4）
  图2 shr-airflow     冷风比决定的温差天花板与 B/A 级冗余对照（3.4）
  图3 scene-topology  五类典型场景「痛点 -> 配置 -> 价值」骨架（五）

布局纪律（见 content-factory §7.3 配图避坑清单）：
  - 全画布只用一个 axes（数据坐标 0~W, 0~H），绝不混用 add_axes 的比例坐标；
  - savefig 不加 bbox_inches="tight"，避免裁剪错位；
  - 框宽按最长一行字数反推（字号 8.2 时 1 个中文字约占 0.112 数据单位）；
  - 先定各区块 top/bottom 与块间距（>=0.35），再分配块内行位；
  - 全局字体 Microsoft YaHei，戒用无字形符号（↔ / ✓ / ₂），温度写 °C。

Python 教学要点：
  - matplotlib.use("Agg")：无界面后端，必须在 import pyplot 之前调用；
  - os.path.dirname(os.path.abspath(__file__))：用 __file__ 定位脚本目录，
    保证从任意工作目录执行都能把图片写到同一位置；
  - zip(list_a, list_b)：把「数据」与「坐标」两个等长序列逐项配对，
    是循环布局时最清晰的写法；
  - FancyBboxPatch / FancyArrowPatch：分别用于圆角框与带箭头连线；
  - path_effects.withStroke：给压在曲线上的文字加白色描边，保证可读；
  - 列表推导式 [(x, y) for ...] 与 enumerate 配合，避免手写重复坐标。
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

# ---- light 主题配色（浅底深字）----
BG = "#FFFFFF"
INK = "#1F2933"
MUTED = "#5A6570"
GRID = "#E3E8EE"
C1 = "#1F6FEB"   # 主蓝（冷源 / 数据）
C2 = "#0E9F6E"   # 绿（送风 / 合规）
C3 = "#E8833A"   # 橙（热负荷 / 温差）
C4 = "#C2410C"   # 深橙（冗余 / 约束）
C5 = "#7C3AED"   # 紫（监控 / 控制）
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
    """画一个圆角框：fc 填充色、ec 边框色、lw 线宽、ls 线型。"""
    p = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0,rounding_size={r}",
        linewidth=lw, edgecolor=ec, facecolor=fc,
        alpha=alpha, linestyle=ls, zorder=2,
    )
    ax.add_patch(p)
    return p


def txt(ax, x, y, s, size=9.4, color=INK, weight="normal",
        ha="center", va="center", zorder=6, stroke=False):
    """统一字体与字号的文本绘制函数；stroke=True 时加白描边防压线。"""
    t = ax.text(x, y, s, fontsize=size, color=color, weight=weight,
                ha=ha, va=va, zorder=zorder, fontfamily="Microsoft YaHei")
    if stroke:
        # 用白色描边把底部的曲线/网格隔开，保持文字可读
        t.set_path_effects([pe.withStroke(linewidth=3.0, foreground="white")])
    return t


def arrow(ax, x1, y1, x2, y2, color=C1, lw=1.5, ls="-"):
    """画一条带箭头的连线；ls='--' 表示虚线（用于反向/控制链路）。"""
    p = FancyArrowPatch(
        (x1, y1), (x2, y2), arrowstyle="-|>",
        mutation_scale=13, linewidth=lw, color=color,
        connectionstyle="arc3,rad=0", zorder=5, linestyle=ls,
    )
    ax.add_patch(p)
    return p


def header(ax, title, sub=None):
    """图标题 y=8.08、副标题 y=7.52；主体内容顶边控制在 7.25 以下。"""
    txt(ax, W / 2, H - 0.52, title, size=14.0, weight="bold")
    if sub:
        txt(ax, W / 2, H - 1.08, sub, size=9.2, color=MUTED)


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
# 图1：系统架构 —— 冷源侧 + 机组五段 + 机房侧 + 动环监控
# ============================================================
def fig_arch():
    fig, ax = newfig()
    header(ax, "图1  机房精密空调系统架构",
           "冷源供给 -> 机组五段处理 -> 地板静压箱与冷通道 -> 回风闭环；动环监控做全参数反馈")

    # 上排四块：顶边 7.15、底边 5.35，高 1.80；块间留 0.30 通道
    box(ax, 0.30, 5.35, 2.25, 1.80, "#EFF6FF", C1, lw=1.5)
    txt(ax, 1.42, 6.88, "① 冷源侧", size=10.0, weight="bold", color=C1)
    for i, line in enumerate(["压缩机制冷 / 风冷直膨", "冷冻水 7~21°C 供", "复合制冷 / 自然冷却", "A 级双冷源与环形管网"]):
        txt(ax, 1.42, 6.46 - i * 0.34, line, size=8.0, color=INK)

    # 机组五段（本篇主角）：外框 4.60 宽，内部 5 个小框单行排列
    box(ax, 2.85, 5.35, 4.60, 1.80, "#F0FDF6", C2, lw=1.7)
    txt(ax, 5.15, 6.88, "② 机房精密空调机组（五段）", size=10.0, weight="bold", color=C2)
    stages = ["回风\n过滤", "表冷\n盘管", "加湿\n再热", "EC\n风机", "送风\n静压"]
    sw, sh, gx, sx0 = 0.78, 0.86, 0.12, 3.06
    for i, s in enumerate(stages):
        x = sx0 + i * (sw + gx)
        box(ax, x, 5.58, sw, sh, "#FFFFFF", C2, lw=1.1, r=0.10)
        txt(ax, x + sw / 2, 6.01, s, size=8.2, weight="bold", color=C2)
        if i < len(stages) - 1:
            arrow(ax, x + sw + 0.01, 6.01, x + sw + gx - 0.01, 6.01,
                  color=CGREY, lw=1.0)

    box(ax, 7.75, 5.35, 2.45, 1.80, "#FFF7ED", C3, lw=1.5)
    txt(ax, 8.97, 6.88, "③ 机房侧", size=10.0, weight="bold", color=C3)
    for i, line in enumerate(["500 mm 静压箱", "冷通道 18~27°C", "机柜进风 / >4 kW", "上回风 + 通道隔离"]):
        txt(ax, 8.97, 6.46 - i * 0.34, line, size=8.0, color=INK)

    box(ax, 10.50, 5.35, 2.40, 1.80, "#F5F3FF", C5, lw=1.5)
    txt(ax, 11.70, 6.88, "④ 动环监控", size=10.0, weight="bold", color=C5)
    for i, line in enumerate(["温度 / 露点 / 压差", "水阀开度 / 水流量", "漏水与风机状态", "N+X 故障轮值"]):
        txt(ax, 11.70, 6.46 - i * 0.34, line, size=8.0, color=INK)

    # 主链路箭头（水平 y=6.25，不穿过文字）
    arrow(ax, 2.55, 6.25, 2.85, 6.25, color=C1, lw=1.8)
    arrow(ax, 7.45, 6.25, 7.75, 6.25, color=C2, lw=1.8)
    arrow(ax, 10.20, 6.25, 10.50, 6.25, color=C3, lw=1.8)

    # 控制反馈虚线：从④底边绕到机组底边（y=5.00 自由通道，不穿任何框）
    arrow(ax, 11.70, 5.33, 11.70, 5.00, color=C5, lw=1.2, ls="--")
    arrow(ax, 11.70, 5.00, 5.15, 5.00, color=C5, lw=1.2, ls="--")
    arrow(ax, 5.15, 5.00, 5.15, 5.33, color=C5, lw=1.2, ls="--")
    txt(ax, 8.40, 5.00, "出风温度 / 露点闭环反馈", size=8.2, color=C5, stroke=True)

    # 底部左：规范硬约束
    box(ax, 0.45, 1.05, 6.05, 3.55, "#F0FDF6", C2, lw=1.4)
    txt(ax, 3.47, 4.28, "规范硬约束（GB 50174-2017 / GB/T 19413-2024）",
        size=9.8, weight="bold", color=C2)
    left_lines = [
        "冷通道 18~27°C；露点 5.5~15°C 且 RH <=60%（双约束）",
        "显热比 SHR >=0.95；冷风比 <=5.0 W/(m3/h)（标准回温）",
        "AEER >=4.60 / EER >=3.20；过滤 >=C4；绝缘 >=2 MOhm",
        "送回风温差 8~15°C，送风温度高于室内空气露点",
        "正压：对走廊 >=5 Pa、对室外 >=10 Pa；新风两级过滤",
        ">=0.5 um 粒子 <1.76e7 粒/m3；总控中心噪声 <60 dB(A)",
    ]
    for i, line in enumerate(left_lines):
        txt(ax, 0.75, 3.86 - i * 0.46, line, size=8.1, color=INK, ha="left")

    # 底部右：三笔账与冗余
    box(ax, 6.80, 1.05, 5.95, 3.55, "#FFF7ED", C3, lw=1.4)
    txt(ax, 9.77, 4.28, "选型三笔账与冗余边界", size=9.8, weight="bold", color=C3)
    right_lines = [
        "显热 135.2 kW / 总冷量 138.0 kW -> SHR 0.980",
        "按显热配风量 36508 m3/h；冷风比 3.70 <=4.0",
        "地板 500 mm 有效截面 7.60 m2 -> 风速 1.33 m/s",
        "机外余压 100 Pa -> 风机轴功率 1.84 kW/台",
        "B 级 N+1：5 台；A 级每区 N+X：2 区 x 3 台 = 6 台",
        "PUE 1.322（合规 AEER 4.60）vs 1.479（旧机 EER 2.8）",
    ]
    for i, line in enumerate(right_lines):
        txt(ax, 7.10, 3.86 - i * 0.46, line, size=8.1, color=INK, ha="left")

    footer(ax, "依据 GB/T 19413-2024、GB 50174-2017、GB 50462-2024 与工程基准算例绘制（示意图；数值为演示估算）")
    save(fig, "arch-system.png")


# ============================================================
# 图2：冷风比决定的温差天花板与 B/A 级冗余对照
# ============================================================
def fig_shr_airflow():
    fig, ax = newfig()
    header(ax, "图2  冷风比决定的温差上限与等级冗余对照",
           "左：AFR = 0.3367*Δt 把送回风温差锁在门槛线下；右：A 级冗余必须按「每个区域」分别核算")

    # ---------- 左面板：冷风比 vs 送回风温差（线性坐标，手动画刻度与参考线）----------
    box(ax, 0.35, 2.55, 6.10, 4.55, "#F8FAFC", GRID, lw=1.3)
    txt(ax, 3.40, 6.80, "热工三角：冷风比 -> 温差天花板", size=10.0, weight="bold", color=C1)

    # 数据坐标 -> 面板坐标的线性映射（同一个面板内保持比例一致）
    def px(dt):
        return 0.90 + (dt - 6.0) * (5.20 / 10.0)   # Δt 6~16 -> x 0.90~6.10

    def py(afr):
        return 3.25 + (afr - 2.0) * (2.80 / 4.0)   # AFR 2~6 -> y 3.25~6.05

    # 坐标轴骨架
    ax.plot([px(6), px(16)], [py(2), py(2)], color=MUTED, lw=1.2, zorder=3)
    ax.plot([px(6), px(6)], [py(2), py(6)], color=MUTED, lw=1.2, zorder=3)
    for dt in [6, 8, 10, 12, 14, 16]:
        txt(ax, px(dt), py(2) - 0.26, f"{dt}", size=8.0, color=MUTED)
    txt(ax, px(16) - 0.10, py(2) - 0.52, "送回风温差 (C)", size=8.2, color=MUTED, ha="right")
    for afr in [2, 3, 4, 5, 6]:
        txt(ax, px(6) - 0.24, py(afr), f"{afr}", size=8.0, color=MUTED, ha="right")

    # 主曲线 AFR = rho*cp*dt/3600 = 0.3367*dt
    dts = [6 + i * 0.2 for i in range(51)]
    ax.plot([px(d) for d in dts], [py(0.3367 * d) for d in dts],
            color=C3, lw=2.6, zorder=4)
    txt(ax, px(9.7), py(0.3367 * 9.7) + 0.22, "AFR = 0.3367*Δt",
        size=8.6, color=C3, weight="bold", stroke=True)

    # 两道 GB/T 19413-2024 门槛线 + 交点竖线
    for limit, dt_max, col, tag in [
        (4.0, 11.88, C1, "低回温 <=4.0 -> Δt<=11.88"),
        (5.0, 14.85, C2, "标准回温 <=5.0 -> Δt<=14.85"),
    ]:
        ax.plot([px(6), px(16)], [py(limit), py(limit)],
                color=col, lw=1.4, ls="--", zorder=3)
        ax.plot([px(dt_max), px(dt_max)], [py(2), py(limit)],
                color=col, lw=1.1, ls=":", zorder=3)
        ax.plot(px(dt_max), py(limit), "o", color=col, markersize=6.5, zorder=5)
        txt(ax, px(6) + 0.08, py(limit) + 0.14, tag,
            size=8.0, color=col, ha="left", weight="bold", stroke=True)
        # 修复：交点数字原放在轴下方与 12/14 刻度重叠；改放轴上方空白处并加白描边
        txt(ax, px(dt_max), py(2) + 0.18, f"{dt_max}",
            size=8.2, color=col, weight="bold", stroke=True)

    # ---------- 右面板：B 级 N+1 vs A 级分区 N+X ----------
    box(ax, 6.75, 2.55, 6.10, 4.55, "#F8FAFC", GRID, lw=1.3)
    txt(ax, 9.80, 6.80, "可用率三角：等级 x 每区冗余 x 单台显热",
        size=10.0, weight="bold", color=C4)

    # 用全画布坐标直接画对比条（不用 sub-axes，避免坐标错位）
    txt(ax, 9.80, 6.32, "单台 50 kW x SHR 0.95 = 47.5 kW 有效显热；总需求 135.2 kW",
        size=8.2, color=MUTED)
    bars = [
        # (标签, 需求显热, 故障后可用显热, y中心)
        ("B 级 N+1\n(4 用 1 备 = 5 台)", 135.2, 190.0, 5.15),
        ("A 级每区 N+X\n(2 区 x 2 用 1 备 = 6 台)", 67.6, 95.0, 3.55),
    ]
    # 修复：原 x0=8.60 / scale=0.0145 使首行「可用 190.0 kW（余量 40.5%）」被右边界裁切；
    # 改左移起点、缩小比例并精简标签，右缘 + 文字总宽 < 12.85
    x0, scale = 8.35, 0.0130   # 190 kW -> 2.47 单位宽，右缘 10.82
    for label, need, avail, cy in bars:
        txt(ax, 6.95, cy + 0.35, label, size=8.4, color=INK, ha="left", weight="bold")
        # 需求条（蓝）
        box(ax, x0, cy + 0.02, need * scale, 0.30, "#DBEAFE", C1, lw=1.0, r=0.05)
        txt(ax, x0 + need * scale + 0.08, cy + 0.17, f"需求 {need:.1f} kW",
            size=8.0, color=C1, ha="left", stroke=True)
        # 故障后可用条（绿）
        box(ax, x0, cy - 0.38, avail * scale, 0.30, "#D1FAE5", C2, lw=1.0, r=0.05)
        txt(ax, x0 + avail * scale + 0.08, cy - 0.23, f"可用 {avail:.1f} kW (+40.5%)",
            size=8.0, color=C2, ha="left", stroke=True)
    txt(ax, 9.80, 2.85, "A 级按「每个区域」冗余：全场凑数不等于分区容错",
        size=8.6, color=C4, weight="bold")

    # 底部统一结论条
    box(ax, 0.45, 1.05, 12.30, 1.15, "#EFF6FF", C1, lw=1.5)
    txt(ax, 6.60, 1.82, "热工定风量，冗余定台数：先按显热与冷风比锁 Δt，再按等级逐区配 N+X",
        size=10.2, weight="bold", color=C1)
    txt(ax, 6.60, 1.38, "Δt=11°C -> 风量 36508 m3/h、冷风比 3.70 <=4.0；B 级 5 台 / A 级 6 台，单区故障后余量均为 40.5%",
        size=8.4, color=INK)

    footer(ax, "依据 GB/T 19413-2024 5.7.4/5.7.5、GB 50174-2017 7.3.1/7.5.3 与附录 A、工程基准算例绘制（示意图）")
    save(fig, "shr-airflow.png")


# ============================================================
# 图3：五类典型场景「痛点 -> 配置 -> 价值」
# ============================================================
def fig_scene():
    fig, ax = newfig()
    header(ax, "图3  五类典型应用场景与配置骨架",
           "场景不同，推导链一致：显热负荷 -> 送风量与静压箱 -> 逐区冗余 -> 全年能效")

    # 上排三卡：top=7.12，bottom=4.62，高 2.50
    top_cards = [
        ("企业自建机房", "C/B 级，20~80 kW",
         "舒适机凑冷量、热点与冷凝水",
         "5 台风冷标准回温型 N+1 + 通道隔离",
         "消除热点，PUE 1.479 -> 1.322", C1, "#EFF6FF"),
        ("A 级金融/运营商", "双区域，270 kW IT",
         "单点故障不可接受、全年不停机",
         "每区 2 用 1 备冷冻水型 + 环形管网",
         "单区单机故障不掉温，满足附录 A", C4, "#FEF2F2"),
        ("高密度算力机房", "单柜 >4 kW",
         "房间级送风路径长、风阻大",
         "列间/机柜级末端 EEC 27/80 + 封闭通道",
         "缩短风路，风机占比与 PUE 双降", C3, "#FFF7ED"),
    ]
    for (name, sub, pain, sol, val, col, fc), x in zip(top_cards, [0.30, 4.55, 8.80]):
        box(ax, x, 4.62, 4.10, 2.50, fc, col, lw=1.5)
        txt(ax, x + 2.05, 6.85, name, size=10.2, weight="bold", color=col)
        txt(ax, x + 2.05, 6.50, sub, size=8.2, color=MUTED)
        txt(ax, x + 0.22, 6.05, "痛点：" + pain, size=8.1, color=INK, ha="left")
        txt(ax, x + 0.22, 5.52, "配置：" + sol, size=8.1, color=INK, ha="left")
        txt(ax, x + 0.22, 4.92, "价值：" + val, size=8.1, color=col, ha="left", weight="bold")

    # 中间共性骨架条（上排底 4.62，下排顶 3.95，留 0.67 通道）
    txt(ax, W / 2, 4.28, "共性骨架：GB/T 19413-2024 检测报告 + GB 50174-2017 气流组织 + GB 50462-2024 施工验收",
        size=9.0, color=C2, weight="bold")

    # 下排两卡：top=3.95，bottom=1.40，高 2.55
    bot_cards = [
        ("北方/西北干冷地区", "冬季干燥、自然冷源充足",
         "加湿与再热电费高，冷/热对冲严重",
         "复合制冷型 + 新风单独除湿 + 露点主控",
         "自然冷却节能 25.5%，避开 210 kW 对冲", C2, "#F0FDF6"),
        ("边缘/通信基站机房", "无人值守、市电不稳、粉尘大",
         "巡检困难、滤网堵塞与单点停机",
         "小型风冷/复合型 + 远程动环 + >=C4 过滤",
         "少巡检、少故障，告警直达运维", C5, "#F5F3FF"),
    ]
    for (name, sub, pain, sol, val, col, fc), x in zip(bot_cards, [2.30, 7.00]):
        box(ax, x, 1.40, 3.90, 2.55, fc, col, lw=1.5)
        txt(ax, x + 1.95, 3.62, name, size=10.2, weight="bold", color=col)
        txt(ax, x + 1.95, 3.28, sub, size=8.2, color=MUTED)
        txt(ax, x + 0.20, 2.84, "痛点：" + pain, size=8.0, color=INK, ha="left")
        txt(ax, x + 0.20, 2.32, "配置：" + sol, size=8.0, color=INK, ha="left")
        txt(ax, x + 0.20, 1.74, "价值：" + val, size=8.0, color=col, ha="left", weight="bold")

    footer(ax, "依据 GB 50174-2017 附录 A、GB/T 19413-2024、GB 50462-2024 与工程基准算例绘制（示意图）")
    save(fig, "scene-topology.png")


if __name__ == "__main__":
    fig_arch()
    fig_shr_airflow()
    fig_scene()
    print("all figures done")
