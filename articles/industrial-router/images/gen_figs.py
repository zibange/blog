# -*- coding: utf-8 -*-
"""工业路由器产品综述 —— 三张矢量示意图（可复现脚本）

图序严格按正文出现顺序：
  图1 arch-system      系统架构：现场接入 -> 路由器四层引擎 -> 蜂窝网与中心网关（1.3）
  图2 link-budget      上行有效吞吐三级折扣 + 频段—距离自由空间损耗（2.3）
  图3 scene-topology   五类典型场景「痛点 -> 配置 -> 价值」骨架（五）

布局纪律（见 content-factory §7.3 配图避坑清单）：
  - 图 1/3 全画布只用一个 axes（数据坐标 0~W, 0~H）；图 2 右侧曲线另开固定比例
    add_axes，并且 savefig 不加 bbox_inches="tight" —— 两种坐标系混用时若加 tight
    裁剪会错位（见 content-factory §7.3 踩坑记录）；
  - 框宽按最长一行字数反推（字号 9.0 时 1 个中文字约占 0.12 数据单位）；
  - 先定区块 top/bottom 与间距（>=0.30），再分配块内行位；
  - 全局字体 Microsoft YaHei，戒用无字形符号（↔ / ✓ / ✗ / ₂），温度写 °C。

Python 教学要点：
  - matplotlib.use("Agg")：无界面后端，必须在 import pyplot 之前调用；
  - os.path.dirname(os.path.abspath(__file__))：用 __file__ 定位脚本目录，
    保证从任意工作目录执行都能把图片写到同一位置；
  - zip(labels, values, xs)：把多组等长序列逐项配对，画柱状图时最清晰；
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
C1 = "#1F6FEB"   # 主蓝（现场接入 / 数据上行）
C2 = "#0E9F6E"   # 绿（达标 / 有效回传）
C3 = "#E8833A"   # 橙（损耗 / 折扣）
C4 = "#C2410C"   # 深橙（红线 / 禁止边界）
C5 = "#7C3AED"   # 紫（路由与安全引擎）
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
# 图1：系统架构 —— 现场接入 / 路由器四层引擎 / 广域与中心
# ============================================================
def fig1_arch():
    fig, ax = newfig()
    header(ax, "图 1  工业路由器系统架构",
           "分散现场经宽压宽温网关主动发起加密隧道回传：增益与频段定覆盖，上行有效吞吐定业务，生存时间定冗余")

    # ---- 三列标题（y=7.10，与副标题 y=7.52 留 0.42；首行框顶 <=6.80）----
    txt(ax, 2.05, 7.10, "现场接入层（恶劣环境）", size=10.8, weight="bold", color=C1)
    txt(ax, 6.57, 7.10, "工业路由器本体（四层引擎）", size=10.8, weight="bold", color=C5)
    txt(ax, 11.12, 7.10, "广域回传与中心侧", size=10.8, weight="bold", color=C2)

    # 左列四张卡片（x=0.35, w=3.40；字号 9.2 时每行 <=24 字）
    left = [
        (5.88, "PLC / 仪表 / 摄像机", "GE×2~5 · RS-232/485 · DI/DO", LIGHT1, C1),
        (4.62, "DC 9~36 V 宽压 + 备电", "隔离 · 反接 · 峰值电流要留余量", LIGHT1, C1),
        (3.36, "宽温与防护结构", "-40~+75 °C 标称 · IP30 / IP65", LIGHT3, C3),
        (2.10, "浪涌与等电位接地", "GB/T 17626.5 · 4 kV 波形须分清", LIGHT3, C3),
    ]
    for y, t1, t2, fc, ec in left:
        draw_card(ax, 0.35, y, 3.40, 0.92, t1, t2, fc, ec)

    # 中部外层大框与四个内部阶段（y 1.92~6.80）
    box(ax, 4.25, 1.92, 4.65, 4.88, "#FAFAFC", C5, lw=1.7)
    txt(ax, 6.57, 6.48, "路由 · 安全 · 链路 · 运维", size=10.4, weight="bold", color=C5)
    stages = [
        (5.35, "① 现场接入与协议转换", "串口透传 · VLAN · QoS 分队列", LIGHT1, C1),
        (4.22, "② 路由与安全引擎", "NAT · 防火墙 · IPsec / WireGuard", LIGHT5, C5),
        (3.09, "③ 多链路管理与切换", "双 SIM · 5G / 4G / 有线 WAN", LIGHT3, C3),
        (1.96, "④ 运维与边缘层", "心跳 · 看门狗 · 双分区 OTA · 缓存", LIGHT2, C2),
    ]
    for y, t1, t2, fc, ec in stages:
        draw_card(ax, 4.50, y, 4.15, 0.90, t1, t2, fc, ec, ts=8.9, ss=8.1)

    # 右列四张卡片（x=9.40, w=3.45）
    right = [
        (5.88, "运营商蜂窝网 + APN", "4G Cat.4 / 5G NR · CGNAT", LIGHT2, C2),
        (4.62, "中心网关 / 云平台", "路由器主动发起 VPN 隧道", LIGHT2, C2),
        (3.36, "安全边界与合规", "GB/T 42126.4 · GB/T 22239", LIGHT5, C5),
        (2.10, "准入与批量纳管", "CMIIT ID · 进网许可 · 零接触", LIGHT1, C1),
    ]
    for y, t1, t2, fc, ec in right:
        draw_card(ax, 9.40, y, 3.45, 0.92, t1, t2, fc, ec, ts=9.1, ss=8.2)

    # ---- 连线：全部走水平通道，不穿框 ----
    arrow(ax, 3.78, 6.34, 4.48, 6.34, color=C1)
    arrow(ax, 3.78, 5.08, 4.48, 5.08, color=C1)
    arrow(ax, 3.78, 3.82, 4.48, 3.82, color=C3)
    arrow(ax, 8.92, 5.80, 9.38, 5.80, color=C2)
    arrow(ax, 8.92, 4.54, 9.38, 4.54, color=C2)
    arrow(ax, 8.92, 3.28, 9.38, 3.28, color=C5)
    arrow(ax, 8.92, 2.02, 9.38, 2.02, color=C1)
    # 红线：禁止公网入站管理（虚线反向，标签放在通道上方空白处）
    arrow(ax, 9.38, 6.42, 8.92, 6.42, color=C4, ls="--", lw=1.4)
    txt(ax, 9.15, 6.68, "禁入站", size=7.8, color=C4, weight="bold", stroke=True)

    # ---- 底部结论条 ----
    box(ax, 0.35, 0.98, 12.50, 0.72, LIGHT3, C3, lw=1.2)
    txt(ax, 6.60, 1.34,
        "关键口径：双 SIM 切换 20~28 s 保「不断联」不保「不中断」· 闭环控制留在现场有线网，蜂窝只传监控与调度",
        size=9.1, weight="bold", color=C4)

    footer(ax, "依据：GB/T 42126.1-2022 / .4-2026；GB/T 22239-2019；SRRC 型号核准与进网许可。示意图，非实物。")
    save(fig, "arch-system.png")


# ============================================================
# 图2：上行有效吞吐三级折扣 + 频段—距离自由空间损耗
# ============================================================
def fig2_link_budget():
    fig, ax = newfig()
    header(ax, "图 2  上行有效吞吐三级折扣与频段覆盖代价",
           "左：Cat.4 上行 50 Mbps 经空口与小包 VPN 后只剩约 10.9 Mbps；右：频率越高，同距离损耗越大")

    # ---- 左面板：柱状图（x 0.65~7.35, y 2.35~6.10）----
    txt(ax, 4.00, 6.88, "LTE Cat.4 上行：50 Mbps 到有效业务（Mbps）", size=10.4, weight="bold", color=C1)

    y0 = 2.35
    scale = 0.066  # 50 Mbps -> 3.30 单位，顶 5.65；40 Mbps 参考线在 4.99
    ax.plot([0.75, 7.35], [y0, y0], color=MUTED, lw=1.0, zorder=1)
    names = ["标称上行\n峰值", "空口效率后\n(×0.35)", "小包 VPN 后\n(×0.625)"]
    vals = [50.0, 17.5, 10.94]
    colors = [C1, C3, C4]
    xs = [1.55, 3.85, 6.15]
    bw = 0.85
    for x, v, c, nm in zip(xs, vals, colors, names):
        ax.bar([x], [v * scale], width=bw, bottom=y0, color=c, edgecolor="white", linewidth=0.9, zorder=3)
        txt(ax, x, y0 + v * scale + 0.16, f"{v:.1f}", size=9.0, color=c, weight="bold")
        txt(ax, x, y0 - 0.30, nm, size=8.6, color=INK)
    # 20 路 2 Mbps 视频需求 40 Mbps 参考线（用 legend 风格标注，不压柱）
    y_ref = y0 + 40.0 * scale
    ax.plot([0.85, 7.25], [y_ref, y_ref], color=C4, lw=1.6, ls="--", zorder=5)
    txt(ax, 4.05, y_ref + 0.22, "20 路视频需 40 Mbps（含突发更高）",
        size=8.3, color=C4, weight="bold", stroke=True)

    # ---- 右面板：FSPL 随距离曲线（x 8.15~12.85, y 2.35~6.05）----
    txt(ax, 10.50, 6.88, "自由空间损耗 FSPL（dB）", size=10.4, weight="bold", color=C3)
    # 用一个位于主画布内的常规坐标轴画曲线，坐标范围固定，避免全画布/插图混用
    axp = fig.add_axes([0.625, 0.275, 0.345, 0.425])
    axp.set_facecolor("#FAFAFC")
    for spine in ["top", "right"]:
        axp.spines[spine].set_visible(False)
    axp.set_xlim(1, 20)
    axp.set_ylim(80, 140)
    axp.set_xticks([2, 5, 10, 15, 20])
    axp.set_yticks([90, 105, 120, 135])
    axp.tick_params(labelsize=8)
    axp.set_xlabel("距离 (km)", fontsize=8.5)
    axp.set_ylabel("FSPL (dB)", fontsize=8.5)
    axp.grid(True, color=GRID, lw=0.7, zorder=0)
    for freq, color, lab in [(700, C2, "700 MHz (n28)"), (1800, C1, "1800 MHz (B3)"), (3500, C4, "3500 MHz (n78)")]:
        ds = [1 + i * 0.2 for i in range(96)]
        fs = [32.44 + 20 * math.log10(freq) + 20 * math.log10(d) for d in ds]
        axp.plot(ds, fs, color=color, lw=2.0, label=lab, zorder=3)
    # 算例 2 的允许 FSPL 上限 120.5 dB（加入图例，避免在轴外贴字压住刻度标签）
    axp.axhline(120.5, color=C3, lw=1.5, ls="--", zorder=4,
                label="120.5 dB 预算上限")
    axp.legend(fontsize=7.4, loc="lower right", frameon=True, facecolor="white",
               edgecolor=GRID, labelcolor=INK)

    # 分隔竖线
    ax.plot([7.70, 7.70], [1.00, 7.20], color=GRID, lw=1.3, zorder=1)

    # ---- 底部通栏结论 ----
    box(ax, 0.55, 1.02, 12.00, 0.66, LIGHT3, C3, lw=1.1)
    txt(ax, 6.55, 1.35,
        "10 km 处 n78 比 n28 多损耗 14 dB，覆盖半径约缩至 1/2.5；视频回传先算上行有效吞吐，不看下行峰值",
        size=8.9, weight="bold", color=C4)

    footer(ax, "依据：FSPL 公式与算例 1/2/3/4/13 工程推演（演示估算）；具体覆盖以现场路测与型号核准指标为准。")
    save(fig, "link-budget.png")


# ============================================================
# 图3：五类典型场景「痛点 -> 配置 -> 价值」骨架
# ============================================================
def fig3_scene_topology():
    fig, ax = newfig()
    header(ax, "图 3  工业路由器五类典型场景拓扑",
           "所有场景共用三条底线：链路预算与上行有效吞吐 · 业务生存时间定冗余 · 主动发起加密隧道")

    # 列标题（y=6.85，表头框顶 7.08，与副标题 7.52 留 0.44）
    cols = [(0.35, 2.00, "应用场景", C1),
            (2.55, 3.45, "现场痛点", C3),
            (6.20, 3.65, "推荐配置", C5),
            (10.05, 2.80, "交付价值", C2)]
    for x, w, title, c in cols:
        box(ax, x, 6.62, w, 0.46, "#F4F6F9", c, lw=1.1, r=0.10)
        txt(ax, x + w / 2, 6.85, title, size=9.8, weight="bold", color=c)

    rows = [
        ("电力 / 配电", "点位野外分散，强电磁干扰与雷击频发",
         "宽压隔离 + 双 SIM 异网 + 4 kV 浪涌与等电位", "遥测遥控加密回传"),
        ("市政水文环保", "井内河岸无市电、信号弱、巡检难",
         "低频段 Cat.1 + 定向天线 + 备电与本地缓存", "按年核算电量流量"),
        ("工厂 PLC 运维", "禁止公网入站端口，需跨省调试留痕",
         "主动发起 VPN + 双向证书 + 白名单与审计", "不暴露 PLC 到公网"),
        ("移动载体", "跨基站频繁切换，车内振动与宽压波动",
         "车载宽压抗振 + 双运营商 + GNSS + 专网", "切换不断会话"),
        ("临时与应急", "无有线资源，部署窗口以小时计",
         "预置 APN 与证书模板 + 按上行核算视频路数", "小时级开通可复用"),
    ]
    row_h = 0.88
    ys = [5.56, 4.56, 3.56, 2.56, 1.56]
    for y, (scene, pain, cfg, val) in zip(ys, rows):
        box(ax, 0.35, y, 2.00, row_h, LIGHT1, C1, lw=1.1)
        txt(ax, 1.35, y + row_h / 2, scene, size=9.2, weight="bold", color=C1)
        box(ax, 2.55, y, 3.45, row_h, LIGHT3, C3, lw=1.0)
        txt(ax, 4.27, y + row_h / 2, pain, size=8.6, color=INK, ha="center")
        box(ax, 6.20, y, 3.65, row_h, LIGHT5, C5, lw=1.0)
        txt(ax, 8.02, y + row_h / 2, cfg, size=8.5, color=INK, ha="center")
        box(ax, 10.05, y, 2.80, row_h, LIGHT2, C2, lw=1.1)
        txt(ax, 11.45, y + row_h / 2, val, size=8.9, weight="bold", color=C2)
        # 行内流程箭头：走列间隙，不穿框
        for xa, xb in [(2.38, 2.52), (6.03, 6.17), (9.88, 10.02)]:
            arrow(ax, xa, y + row_h / 2, xb, y + row_h / 2, color=MUTED, lw=1.1)

    # 底部红线提示条（y=0.96~1.42，最后一行底 1.56，留 0.14）
    box(ax, 0.35, 0.96, 12.50, 0.46, LIGHT4, C4, lw=1.1, r=0.10)
    txt(ax, 6.60, 1.19,
        "红线：闭环控制留在现场有线网 · 双 SIM 保不断联不保不中断 · 查验 CMIIT ID、进网许可与逐项试验报告",
        size=8.7, weight="bold", color=C4)

    footer(ax, "依据：GB/T 42126.1/.4、GB/T 22239-2019 与算例 1~14 工程选型建议（演示估算，以机型手册为准）。示意图。")
    save(fig, "scene-topology.png")


if __name__ == "__main__":
    fig1_arch()
    fig2_link_budget()
    fig3_scene_topology()
