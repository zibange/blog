# -*- coding: utf-8 -*-
"""热成像摄像机产品综述 —— 三张矢量示意图（可复现脚本）

图序严格按正文出现顺序：
  图1 arch-system      系统架构：目标辐射 -> 锗光学/探测器 -> NUC/测温 -> 编码联网（1.3）
  图2 ifov-distance    IFOV 与 3x3 准则的最小可分辨尺寸 / 50 mm 端子可诊断距离（2.4）
  图3 scene-topology   五类典型场景「痛点 -> 配置 -> 价值」骨架（五）

布局纪律（见 content-factory §7.3 配图避坑清单）：
  - 全画布 axes 与 add_axes 混用时，savefig 不加 bbox_inches="tight"（否则坐标错位）；
  - 框宽按最长一行字数反推（字号 9.0 时 1 个中文字约占 0.12 数据单位）；
  - 先定区块 top/bottom 与间距（>=0.30），再分配块内行位；
  - 全局字体 Microsoft YaHei，戒用无字形符号（↔ / ✓ / ✗ / ₂），温度写 °C。

Python 教学要点：
  - matplotlib.use("Agg")：无界面后端，必须在 import pyplot 之前调用；
  - os.path.dirname(os.path.abspath(__file__))：用 __file__ 定位脚本目录，
    保证从任意工作目录执行都能把图片写到同一位置；
  - zip(labels, values, colors)：把多组等长序列逐项配对，画柱状图时最清晰；
  - FancyBboxPatch / FancyArrowPatch：分别用于圆角框与带箭头连线；
  - path_effects.withStroke：给压在色块或虚线上的文字加白色描边，保证可读；
  - 函数把「画框 + 写两行字」封装成 draw_card()，减少重复坐标错误。
"""
import os
import math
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
C1 = "#1F6FEB"   # 主蓝（辐射入射 / 数据上行）
C2 = "#0E9F6E"   # 绿（达标 / 输出价值）
C3 = "#E8833A"   # 橙（损耗 / 注意）
C4 = "#C2410C"   # 深橙（红线 / 禁止边界）
C5 = "#7C3AED"   # 紫（核心处理引擎）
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
    """画一条带箭头的连线；ls='--' 表示虚线（用于边界/禁止链路）。"""
    p = FancyArrowPatch(
        (x1, y1), (x2, y2), arrowstyle="-|>",
        mutation_scale=13, linewidth=lw, color=color,
        connectionstyle="arc3,rad=0", zorder=5, linestyle=ls,
    )
    ax.add_patch(p)
    return p


def draw_card(ax, x, y, w, h, title, sub, fc, ec, ts=9.2, ss=8.2):
    """封装「圆角框 + 两行文字」：避免每张卡片重复写坐标与字号。"""
    box(ax, x, y, w, h, fc, ec)
    txt(ax, x + w / 2, y + h * 0.66, title, size=ts, weight="bold", color=ec)
    txt(ax, x + w / 2, y + h * 0.28, sub, size=ss, color=MUTED)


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
# 图1：系统架构 —— 目标辐射 / 摄像机五层引擎 / 输出与联动
# ============================================================
def fig1_arch():
    fig, ax = newfig()
    header(ax, "图 1  热成像摄像机系统架构",
           "目标自发 8~14 μm 辐射经锗光学与焦平面转换为温度图像：NETD 定灵敏度，IFOV 定可辨尺寸，发射率定测温可信度")

    # ---- 三列标题（y=7.10，与副标题 y=7.52 留 0.42；首行框顶 <=6.80）----
    txt(ax, 2.05, 7.10, "目标与环境（无需补光）", size=10.8, weight="bold", color=C1)
    txt(ax, 6.57, 7.10, "热成像摄像机本体（五层）", size=10.8, weight="bold", color=C5)
    txt(ax, 11.12, 7.10, "输出、联动与合规", size=10.8, weight="bold", color=C2)

    # 左列四张卡片（x=0.35, w=3.40）
    left = [
        (5.88, "人员 / 车辆 / 发热设备", "常温约 300 K · 峰值约 9.66 μm", LIGHT1, C1),
        (4.62, "无光 · 轻雾 · 浓烟", "8~14 μm 长波大气窗口", LIGHT1, C1),
        (3.36, "目标—背景温差 >=3 K", "GA/T 1708 5.3.9 距离条件", LIGHT3, C3),
        (2.10, "普通玻璃遮挡", "长波近似不透，须开锗窗", LIGHT4, C4),
    ]
    for y, t1, t2, fc, ec in left:
        draw_card(ax, 0.35, y, 3.40, 0.92, t1, t2, fc, ec)

    # 中部外层大框与五个内部阶段（y 1.92~6.80）
    box(ax, 4.25, 1.92, 4.65, 4.88, "#FAFAFC", C5, lw=1.7)
    # h=0.76、ys=[5.96,4.80,3.80,2.90,2.00]：块间留 0.14~0.40，避免 4/5 框重叠
    stages = [
        (5.96, "① 锗光学 + NUC 快门", "F/1.0~1.4 · 窗口加热除霜", LIGHT1, C1),
        (4.80, "② 焦平面探测器 + ROIC", "VOx / a-Si · 160x120~640x480", LIGHT5, C5),
        (3.80, "③ NUC / ISP / 伪彩", "盲元替代 · 14 bit · 白热黑热", LIGHT5, C5),
        (2.90, "④ 测温反演与双光谱融合", "发射率修正 · 配准 · 目标检测", LIGHT3, C3),
        (2.00, "⑤ 编码联网与报警 I/O", "H.265 双码流 · GB/T 28181", LIGHT2, C2),
    ]
    for y, t1, t2, fc, ec in stages:
        draw_card(ax, 4.50, y, 4.15, 0.76, t1, t2, fc, ec, ts=8.9, ss=8.0)

    # 右列四张卡片（x=9.40, w=3.45）
    right = [
        (5.88, "点 / 区域 / 最高温追踪", "±2 °C 或 ±2% 取大者", LIGHT3, C3),
        (4.62, "周界与设备联动告警", "越界 + 温差 + 可见光复核", LIGHT2, C2),
        (3.36, "视频联网与证据留存", "GB/T 25724 · GB/T 28181", LIGHT2, C2),
        (2.10, "标定与检验报告", "JJF 1187 · 168 h 稳定性", LIGHT1, C1),
    ]
    for y, t1, t2, fc, ec in right:
        draw_card(ax, 9.40, y, 3.45, 0.92, t1, t2, fc, ec)

    # ---- 连线：全部走水平通道，不穿框 ----
    arrow(ax, 3.78, 6.34, 4.48, 6.34, color=C1)
    arrow(ax, 3.78, 5.08, 4.48, 5.08, color=C1)
    arrow(ax, 3.78, 3.82, 4.48, 3.82, color=C3)
    arrow(ax, 8.92, 6.13, 9.38, 6.13, color=C3)
    arrow(ax, 8.92, 5.08, 9.38, 5.08, color=C2)
    arrow(ax, 8.92, 3.82, 9.38, 3.82, color=C2)
    arrow(ax, 8.92, 2.56, 9.38, 2.56, color=C1)
    # 红线：禁止用普通玻璃隔窗（虚线反向，标签放在通道上方空白处）
    arrow(ax, 3.78, 6.84, 4.48, 6.84, color=C4, ls="--", lw=1.4)
    txt(ax, 4.13, 7.06, "禁隔玻璃", size=7.6, color=C4, weight="bold", stroke=True)

    # ---- 底部结论条 ----
    box(ax, 0.35, 0.98, 12.50, 0.72, LIGHT3, C3, lw=1.2)
    txt(ax, 6.60, 1.34,
        "关键口径：NETD 不是 MRTD · 标称距离绑定 3 K 温差与 3 km 能见度 · 168 h 稳定性不是 MTBF 数值",
        size=9.0, weight="bold", color=C4)

    footer(ax, "依据：GA/T 1708-2020、GB/T 19870-2018、GB/T 38238-2019、DL/T 664-2025。示意图，非实物。")
    save(fig, "arch-system.png")


# ============================================================
# 图2：IFOV 与 3x3 准则 —— 最小可分辨目标尺寸 / 50 mm 端子距离
# ============================================================
def fig2_ifov_distance():
    fig, ax = newfig()
    header(ax, "图 2  空间分辨力与距离门槛（640x480 探测器）",
           "左：3x3 像元门槛下最小可分辨目标尺寸随距离增长；右：50 mm 接线端子的最远可诊断距离")

    # 两个独立固定比例 axes，避免与全画布坐标轴混用产生裁剪错位
    # x 轴标签与底部结论框之间留足 0.80 数据单位（~0.09 图幅比例）
    ax1 = fig.add_axes([0.075, 0.295, 0.395, 0.430])
    ax2 = fig.add_axes([0.580, 0.295, 0.365, 0.430])
    for a in (ax1, ax2):
        a.set_facecolor("#FAFAFC")
        for spine in ("top", "right"):
            a.spines[spine].set_visible(False)
        a.grid(True, color=GRID, lw=0.7, zorder=0)
        a.tick_params(labelsize=8)
    ax1.set_xlabel("距离 (m)", fontsize=8.5)
    ax1.set_ylabel("最小目标尺寸 (mm)", fontsize=8.5)
    ax1.set_xlim(0, 120)
    ax1.set_ylim(0, 260)
    ax1.set_xticks([0, 30, 60, 90, 120])
    ax1.set_yticks([0, 50, 100, 150, 200, 250])

    # 三档镜头：水平视场角 -> IFOV(mrad) -> 3*d*IFOV(mm)
    lenses = [(25, C1, "25°  (0.682 mrad)"),
              (12, C3, "12°  (0.327 mrad)"),
              (7, C2, "7°  (0.191 mrad)")]
    ds = [i * 2 for i in range(61)]
    for fov, color, lab in lenses:
        ifov = math.radians(fov) / 640  # 单像元张角（rad）
        sizes = [3 * d * ifov * 1000 for d in ds]
        ax1.plot(ds, sizes, color=color, lw=2.1, label=lab, zorder=3)
    ax1.legend(fontsize=7.6, loc="upper left", frameon=True,
               facecolor="white", edgecolor=GRID, labelcolor=INK, title="水平视场 (IFOV)",
               title_fontsize=7.6)

    # 右面板：50 mm 端子三档镜头最远可诊断距离（3x3 门槛反推）
    ax2.set_ylabel("50 mm 端子最远可诊断距离 (m)", fontsize=8.5)
    ax2.set_ylim(0, 110)
    ax2.set_yticks([0, 20, 40, 60, 80, 100])
    labels = ["25°", "12°", "7°"]
    vals = [24.4, 50.9, 87.3]
    cols = [C1, C3, C2]
    bars = ax2.bar(labels, vals, width=0.52, color=cols, edgecolor="white", linewidth=0.9, zorder=3)
    # 数值放柱内白字：避免 30 m 虚线穿过第一根柱上方的 24.4 m 标签（首版踩坑）
    for b, v in zip(bars, vals):
        ax2.text(b.get_x() + b.get_width() / 2, v / 2, f"{v:.1f} m",
                 ha="center", va="center", fontsize=8.8, weight="bold", color="white", zorder=5)
    # DL/T 664-2025 4.4.1 建议：30 m 内 <=0.23 mrad（7 度档刚好压近）
    ax2.axhline(30, color=C4, lw=1.5, ls="--", zorder=4, label="30 m 参考线")
    ax2.legend(fontsize=7.6, loc="upper left", frameon=True,
               facecolor="white", edgecolor=GRID, labelcolor=INK)

    # 中部标题（y=6.88，与副标题 7.52 留 0.64；axes 顶在图幅 0.725 ≈ 数据 6.24）
    txt(ax, 3.30, 6.88, "最小目标尺寸 = 3 x 距离 x IFOV", size=10.2, weight="bold", color=C1)
    txt(ax, 10.00, 6.88, "50 mm 端子：24.4 / 50.9 / 87.3 m", size=10.2, weight="bold", color=C3)

    # 底部通栏结论
    box(ax, 0.55, 1.02, 12.00, 0.66, LIGHT3, C3, lw=1.1)
    txt(ax, 6.55, 1.35,
        "DL/T 664-2025 4.4.1：10 / 20 / 30 m 内建议 IFOV <=0.68 / 0.4 / 0.23 mrad，本质即 3x3 像元覆盖约 2 cm 部件",
        size=8.8, weight="bold", color=C4)

    footer(ax, "依据：GB/T 38238-2019 9.1.5、DL/T 664-2025 4.4.1；算例 2/3/8 工程推导（演示估算）。")
    save(fig, "ifov-distance.png")


# ============================================================
# 图3：五类典型场景「痛点 -> 配置 -> 价值」骨架
# ============================================================
def fig3_scene_topology():
    fig, ax = newfig()
    header(ax, "图 3  热成像摄像机五类典型场景拓扑",
           "所有场景共用三条底线：先按 IFOV 定镜头 · 再按 3 K 温差与发射率定测温 · 最后按窗口与供电定安装")

    # 列标题（y=6.85，表头框顶 7.08，与副标题 7.52 留 0.44）
    cols = [(0.35, 2.00, "应用场景", C1),
            (2.55, 3.45, "现场痛点", C3),
            (6.20, 3.65, "推荐配置", C5),
            (10.05, 2.80, "交付价值", C2)]
    for x, w, title, c in cols:
        box(ax, x, 6.62, w, 0.46, "#F4F6F9", c, lw=1.1, r=0.10)
        txt(ax, x + w / 2, 6.85, title, size=9.8, weight="bold", color=c)

    rows = [
        ("周界防范", "夜间无光，草丛与动物造成可见光误报",
         "双光谱 + >=3 K 温差 + 越界时序规则", "误报压到个位数/天"),
        ("变电站 / 配电", "接头与绝缘子过热无法靠人工实时盯",
         "12° / 7° 测温型 + 相对温差 δ 分档", "7x24 连续温升曲线"),
        ("森林防火 / 水域", "大面积无照明，早期烟点难发现",
         "云台式 + 热点检测 + 无线回传", "热点先于可见光发现"),
        ("机房 / 工业炉窑", "柜内热点、保温层缺陷定位困难",
         "固定测温型 + 区域最高温告警", "联动动环与 PLC 预警"),
        ("消防辅助", "浓烟内视线为零，须按专用标准验收",
         "固定类按 XF/T 635-2023，救援用便携类", "浓烟中显示目标轮廓"),
    ]
    row_h = 0.88
    ys = [5.56, 4.56, 3.56, 2.56, 1.56]
    for y, (scene, pain, cfg, val) in zip(ys, rows):
        box(ax, 0.35, y, 2.00, row_h, LIGHT1, C1, lw=1.1)
        txt(ax, 1.35, y + row_h / 2, scene, size=9.2, weight="bold", color=C1)
        box(ax, 2.55, y, 3.45, row_h, LIGHT3, C3, lw=1.0)
        txt(ax, 4.27, y + row_h / 2, pain, size=8.4, color=INK, ha="center")
        box(ax, 6.20, y, 3.65, row_h, LIGHT5, C5, lw=1.0)
        txt(ax, 8.02, y + row_h / 2, cfg, size=8.3, color=INK, ha="center")
        box(ax, 10.05, y, 2.80, row_h, LIGHT2, C2, lw=1.1)
        txt(ax, 11.45, y + row_h / 2, val, size=8.7, weight="bold", color=C2)
        # 行内流程箭头：走列间隙，不穿框
        for xa, xb in [(2.38, 2.52), (6.03, 6.17), (9.88, 10.02)]:
            arrow(ax, xa, y + row_h / 2, xb, y + row_h / 2, color=MUTED, lw=1.1)

    # 底部红线提示条（y=0.96~1.42，最后一行底 1.56，留 0.14）
    box(ax, 0.35, 0.96, 12.50, 0.46, LIGHT4, C4, lw=1.1, r=0.10)
    txt(ax, 6.60, 1.19,
        "红线：普通玻璃不透长波红外 · 不跨条件比较 NETD · 发射率设错可造出近 5 °C 假温度",
        size=8.7, weight="bold", color=C4)

    footer(ax, "依据：GA/T 1708-2020、DL/T 664-2025、XF/T 635-2023 与算例 1~14 工程选型建议（示意图）。")
    save(fig, "scene-topology.png")


if __name__ == "__main__":
    fig1_arch()
    fig2_ifov_distance()
    fig3_scene_topology()
