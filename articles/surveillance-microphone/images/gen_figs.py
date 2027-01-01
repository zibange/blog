# -*- coding: utf-8 -*-
"""监控拾音器产品综述 —— 三张矢量示意图（可复现脚本）

图序严格按正文出现顺序：
  图1 arch-system     系统架构：声学现场 -> 换能/前置/调理/传输/同步与证据（1.3）
  图2 signal-chain    两条音频信号链 + 三条工程红线（2.4）
  图3 compliance-flow 安装与证据合规闭环 + 显式绑定阶段的异常分支（3.4）

布局纪律（见 content-factory §7.3 配图避坑清单）：
  - 全画布单坐标系，savefig 不加 bbox_inches="tight"（避免坐标错位）；
  - 框宽按最长一行字数反推（字号 9.0 时 1 个中文字约占 0.118 数据单位）；
  - 先定区块 top/bottom 与间距（>=0.25），再分配块内行位；
  - 全局字体 Microsoft YaHei，戒用无字形符号（↔ / ✓ / ✗ / ₂），单位写 dB(A)。

Python 教学要点：
  - matplotlib.use("Agg")：无界面后端，必须在 import pyplot 之前调用；
  - os.path.dirname(os.path.abspath(__file__))：以脚本自身位置定位输出目录，
    保证从任意工作目录执行都能把图片写到同一处；
  - matplotlib.patches.FancyBboxPatch / FancyArrowPatch：圆角框与箭头连线；
  - path_effects.withStroke：给压在色块或虚线上的文字加白色描边，保持可读；
  - 把「画框 + 写多行字」封装成 draw_card()，既减少重复坐标错误，也便于统一改字号。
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
C1 = "#1F6FEB"   # 主蓝（声电链路 / 数据上行）
C2 = "#0E9F6E"   # 绿（合规输出 / 证据价值）
C3 = "#E8833A"   # 橙（关键约束 / 工程注意）
C4 = "#C2410C"   # 深橙（红线 / 禁止）
C5 = "#7C3AED"   # 紫（核心处理 / 同步）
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
    """画一条带箭头的连线；ls='--' 表示虚线（用于约束/边界）。"""
    p = FancyArrowPatch(
        (x1, y1), (x2, y2), arrowstyle="-|>",
        mutation_scale=13, linewidth=lw, color=color,
        connectionstyle="arc3,rad=0", zorder=5, linestyle=ls,
    )
    ax.add_patch(p)
    return p


def draw_card(ax, x, y, w, h, title, lines, fc, ec, ts=9.6, ss=8.3):
    """封装「圆角框 + 标题 + 若干行说明」：按行数均分块内 y 位，避免压字。"""
    box(ax, x, y, w, h, fc, ec)
    # 用「距顶边的绝对行距」而非按框高比例分配：
    # 矮卡片（h=1.05~1.15）按比例分配会导致标题与副标题挤在一起（首版即踩此坑）。
    txt(ax, x + w / 2, y + h - 0.28, title, size=ts, weight="bold", color=ec)
    for i, line in enumerate(lines):
        txt(ax, x + w / 2, y + h - 0.58 - i * 0.30, line, size=ss, color=MUTED)


def header(ax, title, sub=None):
    """图标题 y=8.08、副标题 y=7.52；主体内容顶边控制在 7.22 以下。"""
    txt(ax, W / 2, H - 0.52, title, size=14.0, weight="bold")
    if sub:
        txt(ax, W / 2, H - 1.08, sub, size=8.9, color=MUTED)


def footer(ax, s):
    """底部图注来源条：分隔线 y=0.72，文字 y=0.35，主体不低于 0.95。"""
    ax.plot([0.4, W - 0.4], [0.72, 0.72], color=GRID, lw=1.0, zorder=1)
    txt(ax, 0.4, 0.35, s, size=7.9, color=MUTED, ha="left", va="center")


def save(fig, name):
    """固定比例保存（不加 bbox_inches='tight'，避免坐标系错位）。"""
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=140, facecolor=BG)
    plt.close(fig)
    print("saved:", path)


def fig1_arch():
    """图 1：五层声电链路 + 四条工程锚点 + 禁装红线。"""
    fig, ax = newfig()
    header(ax, "监控拾音器系统架构",
           "现场声压 → 换能 → 前置放大 → 调理 → 传输 → 同步与证据；标注四条工程锚点与禁装红线")

    # 顶部声学现场横幅（y 6.35~7.00，与副标题 7.52 留出 0.52 空隙）
    box(ax, 0.40, 6.35, 12.40, 0.65, LIGHT1, C1, lw=1.3)
    txt(ax, 6.60, 6.675,
        "声学现场：检听声源 65 dB(A)@1 m  ｜  背景噪声 <=45 dB(A)  ｜  声压按 1/r 衰减",
        size=9.2, color=C1, weight="bold")

    # 五段链路卡片（y 4.20~6.00，5 张等宽卡片，宽 2.20 / 间隔 0.35）
    stages = [
        ("① 换能层", ["ECM / MEMS 振膜", "声压 → 电容变化"], C1, LIGHT1),
        ("② 前置放大", ["低噪声 JFET / 运放", "输出阻抗宜 <=100 Ω"], C1, LIGHT1),
        ("③ 信号调理", ["AGC · 降噪(SNRI)", "高通去风噪 / AEC"], C5, LIGHT5),
        ("④ 传输层", ["平衡双绞 + 隔离", "或 ADC + 编码上联"], C3, LIGHT3),
        ("⑤ 同步与证据", ["同源校时 + PS 封装", "30 日留存 + 原始哈希"], C2, LIGHT2),
    ]
    xs = [0.40 + i * 2.55 for i in range(5)]  # 0.40, 2.95, 5.50, 8.05, 10.60 -> 末 12.80
    for i, (title, lines, ec, fc) in enumerate(stages):
        draw_card(ax, xs[i], 4.20, 2.20, 1.80, title, lines, fc, ec, ts=9.6, ss=8.2)
        if i < 4:
            arrow(ax, xs[i] + 2.20, 5.10, xs[i + 1], 5.10, color=C1)

    # 从声学现场横幅指向第一段链路的虚线（末端落在第一段框顶边上方）
    arrow(ax, 1.50, 6.35, 1.50, 6.02, color=C1, lw=1.3, ls="--")

    # 三条工程锚点（y 2.35~3.60，与链路底边 4.20 留 0.60 空隙）
    anchors = [
        (0.40, 3.95, "GA/T 1758-2020 电声门槛",
         ["等效噪声级 <=40 dB(A)", "84 dB SPL 下 THD <=3%"], C3, LIGHT3),
        (4.80, 3.60, "链路与同步口径",
         ["长线电容 RC 拐点由 <=100 Ω 保证", "GB/T 28181 编码 / 采集延时 <=200 ms"], C5, LIGHT5),
        (9.20, 3.60, "系统级验收口径",
         ["原始完整性（GB 50395 强条 5.0.5）", "同步记录与同步回放（6.0.7(4)）"], C2, LIGHT2),
    ]
    for x, w, title, lines, ec, fc in anchors:
        draw_card(ax, x, 2.35, w, 1.25, title, lines, fc, ec, ts=9.1, ss=8.0)
    # 虚线从链路底边指向各锚点框顶边（注意不穿框）
    arrow(ax, 2.37, 4.20, 2.37, 3.62, color=C3, lw=1.2, ls="--")
    arrow(ax, 7.10, 4.20, 7.10, 3.62, color=C5, lw=1.2, ls="--")
    arrow(ax, 11.30, 4.20, 11.30, 3.62, color=C2, lw=1.2, ls="--")

    # 底部合规红线（y 0.98~2.03，与锚点框底 2.35 留 0.32）
    box(ax, 0.40, 0.98, 12.40, 1.05, LIGHT4, C4, lw=1.6)
    txt(ax, 6.60, 1.76, "合规红线：声音采集没有「视线边界」", size=9.8, color=C4, weight="bold")
    txt(ax, 6.60, 1.30,
        "国务院令第 799 号第八条禁装区（含窃听隐私）｜ 第十三条显著标识 ｜ 第十七条保存 >=30 日 ｜ 声纹按敏感个人信息对待",
        size=8.3, color=INK)
    footer(ax, "依据：GA/T 1758-2020、GB 50395-2007、GB/T 28181-2022、国务院令第 799 号；工程示意")
    save(fig, "arch-system.png")


def fig2_chain():
    """图 2：模拟远传与数字接入两条信号链 + 右侧三条工程红线。"""
    fig, ax = newfig()
    header(ax, "模拟远传与数字接入两条信号链",
           "上：平衡模拟远传（抗共模与地环路）；下：GB/T 28181 数字接入（编码与同步）；右侧：三条工程红线")

    # 左侧两条链路区域 x 0.40~9.15
    txt(ax, 0.40, 6.98, "A  平衡模拟远传", size=10.2, weight="bold", color=C1, ha="left")
    a_cards = [
        ("拾音器输出", ["额定阻抗宜 <=100 Ω"]),
        ("平衡双绞屏蔽", ["100 m 线电容 ~15 nF"]),
        ("1:1 隔离变压器", ["阻断地环路 / CMRR 60 dB"]),
        ("DVR / NVR 输入", ["10 kΩ 高阻电压桥接"]),
    ]
    xs = [0.40, 2.65, 4.90, 7.15]
    for i, (title, lines) in enumerate(a_cards):
        draw_card(ax, xs[i], 5.75, 2.00, 1.05, title, lines, LIGHT1, C1, ts=9.2, ss=7.9)
        if i < 3:
            arrow(ax, xs[i] + 2.00, 6.27, xs[i + 1], 6.27, color=C1)
    txt(ax, 4.78, 5.35,
        "20 mV 共模：平衡残余 20 μV（比 5.64 mV 信号低 49.0 dB）；12 kHz 衰减仅 -0.055 dB",
        size=8.2, color=MUTED, stroke=True)

    txt(ax, 0.40, 4.78, "B  数字 / 网络拾音", size=10.2, weight="bold", color=C5, ha="left")
    b_cards = [
        ("ADC 采样量化", ["16 kHz / 16 bit"]),
        ("音频编码", ["G.711 64 kbps / AAC"]),
        ("封装与传输", ["PS 封装 + RTP 流"]),
        ("GB/T 28181 平台", ["AAC 流类型 0x0F / PT 102"]),
    ]
    for i, (title, lines) in enumerate(b_cards):
        draw_card(ax, xs[i], 3.42, 2.00, 1.05, title, lines, LIGHT5, C5, ts=9.2, ss=7.7)
        if i < 3:
            arrow(ax, xs[i] + 2.00, 3.94, xs[i + 1], 3.94, color=C5)
    txt(ax, 4.78, 3.02,
        "单路 30 日：PCM 82.94 GB / G.711 20.74 GB；1000 路并发 64.0 Mbps；B 类 12 kHz 需 >=24 kHz 采样",
        size=8.1, color=MUTED, stroke=True)

    # 左侧底部口径提示框（y 1.15~2.40）
    box(ax, 0.40, 1.15, 8.75, 1.25, LIGHT3, C3, lw=1.3)
    txt(ax, 4.78, 2.06, "标准口径提示", size=9.6, weight="bold", color=C3)
    txt(ax, 4.78, 1.72, "GA/T 1758-2020 只适用于有线模拟拾音器，明确排除无线与数字音频输出产品；",
        size=8.3, color=INK)
    txt(ax, 4.78, 1.40, "数字拾音器验收须回归 GB 50395 / GB/T 28181 系统级规范与合同技术附件。",
        size=8.3, color=INK)

    # 右侧三条工程红线列 x 9.70~12.80
    txt(ax, 11.25, 6.98, "三条工程红线", size=10.2, weight="bold", color=C4)
    rules = [
        (5.55, "① 输出阻抗宜 <=100 Ω", ["驱动长线电容，非阻抗匹配"]),
        (4.05, "② 直流 75%~125% 窗口", ["每路/分区独立供电防欠压"]),
        (2.55, "③ 采集延时 <=200 ms", ["与视频同源校时、同步回放"]),
    ]
    for y, title, lines in rules:
        draw_card(ax, 9.70, y, 3.10, 1.15, title, lines, LIGHT4, C4, ts=9.2, ss=8.0)
    box(ax, 9.70, 1.15, 3.10, 0.95, LIGHT3, C3, lw=1.3)
    txt(ax, 11.25, 1.78, "点位合规一票否决", size=9.3, weight="bold", color=C4)
    txt(ax, 11.25, 1.42, "国务院令第 799 号第八条", size=8.2, color=MUTED)

    footer(ax, "依据：GA/T 1758-2020 5.3.4/5.4.2、GB/T 28181-2022 附录 C/F、GB 50395-2007 强条 5.0.5；数值为工程算例")
    save(fig, "signal-chain.png")


def fig3_flow():
    """图 3：安装与证据合规闭环（六步蛇形 + 显式绑定阶段的异常分支）。"""
    fig, ax = newfig()
    header(ax, "安装与证据合规闭环",
           "六步闭环：点位合法性 → 声学勘测 → 链路施工 → 同步验收 → 留存哈希 → 处理留痕")

    xs = [0.45, 4.80, 9.15]
    w = 3.60
    # 第一行：S1 -> S2 -> S3（左到右）
    draw_card(ax, xs[0], 5.35, w, 1.35, "S1  点位合法性排查",
              ["799 号令第八条禁装区", "第十三条显著提示标识"], LIGHT4, C4, ts=9.5, ss=8.2)
    draw_card(ax, xs[1], 5.35, w, 1.35, "S2  声学勘测与选型",
              ["背景噪声 / 临界距离 T60", "A/B 类与指向性图案"], LIGHT1, C1, ts=9.5, ss=8.2)
    draw_card(ax, xs[2], 5.35, w, 1.35, "S3  链路施工与供电",
              ["平衡双绞 + 屏蔽 + 隔离", "独立 12 V，末端 >=9 V"], LIGHT3, C3, ts=9.5, ss=8.2)
    arrow(ax, xs[0] + w, 6.02, xs[1], 6.02, color=C1)
    arrow(ax, xs[1] + w, 6.02, xs[2], 6.02, color=C1)
    # S3 向下到 S4（同列，不穿框）
    arrow(ax, 10.95, 5.35, 10.95, 4.67, color=C1)

    # 第二行：S4 -> S5 -> S6（右到左，蛇形）
    draw_card(ax, xs[2], 3.30, w, 1.35, "S4  同步校时与检听验收",
              ["采集延时 <=200 ms", "校时 <=24 h / 偏差 <=5 s"], LIGHT5, C5, ts=9.5, ss=8.2)
    draw_card(ax, xs[1], 3.30, w, 1.35, "S5  30 日留存与哈希",
              ["原始码流 SHA-256 入台账", "PCM 82.94 GB/路/30 日"], LIGHT2, C2, ts=9.5, ss=8.2)
    draw_card(ax, xs[0], 3.30, w, 1.35, "S6  处理留痕与复核",
              ["AGC/降噪开关状态记录", "GA/T 1431 降噪处理说明"], LIGHT2, C2, ts=9.5, ss=8.2)
    arrow(ax, xs[2], 3.98, xs[1] + w, 3.98, color=C1)
    arrow(ax, xs[1], 3.98, xs[0] + w, 3.98, color=C1)

    # 异常分支带（显式绑定阶段序号，避免 enumerate 顺序错位）
    txt(ax, 0.45, 2.55, "异常分支（显式绑定阶段序号）", size=9.6, weight="bold", color=C4, ha="left")
    draw_card(ax, xs[0], 1.15, w, 1.10, "(S1) 命中禁装区",
              ["立即停装并改点；第 27 条没收+罚款"], LIGHT4, C4, ts=9.0, ss=7.9)
    draw_card(ax, xs[1], 1.15, w, 1.10, "(S4) 失步 / 延时超限",
              ["查同源校时、抖动缓冲与编码帧"], LIGHT3, C3, ts=9.0, ss=7.9)
    draw_card(ax, xs[2], 1.15, w, 1.10, "(S6) 降噪处理无记录",
              ["证据真实性/完整性鉴定效力受损"], LIGHT4, C4, ts=9.0, ss=7.9)

    footer(ax, "依据：国务院令第 799 号、GA/T 1758-2020、GB 50395-2007、GA/T 1431-2017、SF/T 0119-2021")
    save(fig, "compliance-flow.png")


if __name__ == "__main__":
    fig1_arch()
    fig2_chain()
    fig3_flow()
