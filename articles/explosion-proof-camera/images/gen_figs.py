# -*- coding: utf-8 -*-
"""防爆摄像机产品综述 —— 三张矢量示意图（可复现脚本）

图序严格按正文出现顺序：
  图1 arch-system          系统架构：危险环境 -> 隔爆摄像机五层 -> 安全区与合规（1.3）
  图2 explosion-protection 四种防爆型式的能量边界 + 障碍物最小净距（2.4）
  图3 compliance-flow      选型六步 -> 初始检查 -> 周期检查合规闭环（3.4）

布局纪律（见 content-factory §7.3 配图避坑清单）：
  - 全画布 axes 单坐标系，savefig 不加 bbox_inches="tight"（避免坐标错位）；
  - 框宽按最长一行字数反推（字号 8.8 时 1 个中文字约占 0.115 数据单位）；
  - 先定区块 top/bottom 与间距（>=0.25），再分配块内行位；
  - 全局字体 Microsoft YaHei，戒用无字形符号（↔ / ✓ / ✗ / ₂），温度写 °C。

Python 教学要点：
  - matplotlib.use("Agg")：无界面后端，必须在 import pyplot 之前调用；
  - os.path.dirname(os.path.abspath(__file__))：用 __file__ 定位脚本目录，
    保证从任意工作目录执行都能把图片写到同一位置；
  - zip(labels, values, colors)：把多组等长序列逐项配对，画并列卡片时更清晰；
  - FancyBboxPatch / FancyArrowPatch：分别用于圆角框与带箭头连线；
  - path_effects.withStroke：给压在色块或虚线上的文字加白色描边，保证可读；
  - 把「画框 + 写两行字」封装成 draw_card()，减少重复坐标错误。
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
C1 = "#1F6FEB"   # 主蓝（危险区输入 / 数据上行）
C2 = "#0E9F6E"   # 绿（合规 / 输出价值）
C3 = "#E8833A"   # 橙（关键约束 / 注意）
C4 = "#C2410C"   # 深橙（红线 / 禁止）
C5 = "#7C3AED"   # 紫（核心隔爆处理）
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
# 图1：系统架构 —— 危险环境 / 摄像机五层 / 安全区与合规
# ============================================================
def fig1_arch():
    fig, ax = newfig()
    header(ax, "图 1  防爆摄像机系统架构",
           "把成像、补光与电路整体封入认证外壳：区域定 EPL，接合面定不传爆，引入与净距定安装合规")

    # 三列标题（y=7.05，与副标题 y=7.52 留 0.47；首行框顶 <=6.85）
    txt(ax, 2.00, 7.05, "爆炸性危险环境（输入条件）", size=10.6, weight="bold", color=C1)
    txt(ax, 6.60, 7.05, "防爆摄像机本体（五层）", size=10.6, weight="bold", color=C5)
    txt(ax, 11.15, 7.05, "安全区与合规输出", size=10.6, weight="bold", color=C2)

    # 中部五层：h=0.80，step=1.05，顶边 6.85 / 底边 1.85
    mid = [
        ("① 光学与隔爆视窗", "钢化防爆玻璃 + 保护网（抗冲击 3.92 J / 0.981 J）", LIGHT5, C5),
        ("② 成像与腔内置补光", "CMOS/ISP + 红外灯板全置入隔爆腔（非 op is）", LIGHT1, C1),
        ("③ 隔爆承压外壳 Ex db", "耐爆 1.5 倍参考压力 · 接合面 L/i 冷却火焰", LIGHT5, C5),
        ("④ 引入与封堵", "Ex d 格兰 >=5 扣 · 堵头 · 铠装双夹紧", LIGHT3, C3),
        ("⑤ 传输与运维接口", "本安 / 隔爆 AC / 光纤 · 开盖检查", LIGHT2, C2),
    ]
    ys = [6.05, 5.00, 3.95, 2.90, 1.85]
    for (title, sub, fc, ec), y in zip(mid, ys):
        draw_card(ax, 4.15, y, 4.90, 0.80, title, sub, fc, ec, ts=9.4, ss=8.2)
    # 中部竖向顺序箭头（落在 0.25 间隙中）
    for y_top, y_bot in [(6.05, 5.80), (5.00, 4.75), (3.95, 3.70), (2.90, 2.65)]:
        arrow(ax, 6.60, y_top, 6.60, y_bot, color=C5, lw=1.4)

    # 左侧三类场所：与中部第 1/3/5 层水平对齐，箭头不交叉
    left = [
        ("气体 0/1/2 区", "IIA/IIB/IIC · Ga/Gb/Gc", 6.05, LIGHT1, C1),
        ("粉尘 20/21/22 区", "IIIA/IIIB/IIIC · Da/Db/Dc", 3.95, LIGHT3, C3),
        ("煤矿井下（I 类）", "防爆合格证 + MA 双证", 1.85, LIGHT4, C4),
    ]
    for title, sub, y, fc, ec in left:
        draw_card(ax, 0.45, y, 3.10, 0.80, title, sub, fc, ec, ts=9.2, ss=8.0)
        arrow(ax, 3.55, y + 0.40, 4.15, y + 0.40, color=ec, lw=1.6)

    # 右侧三块输出：与中部第 1/3/5 层水平对齐
    right = [
        ("隔离栅 / 安全区供电", "能量边界 Uo<=Ui · Co>=Ci", 6.05, LIGHT2, C2),
        ("光纤 / 钢管铠装回传", ">=3 m 引入段 · 进口处接地", 3.95, LIGHT1, C1),
        ("平台与检查台账", "GB/T 28181 · 初始/<=3 年检查", 1.85, LIGHT2, C2),
    ]
    for title, sub, y, fc, ec in right:
        draw_card(ax, 9.55, y, 3.20, 0.80, title, sub, fc, ec, ts=9.2, ss=8.0)
        arrow(ax, 9.05, y + 0.40, 9.55, y + 0.40, color=ec, lw=1.6)

    # 底部红线框（y=0.90~1.60，与中部第 5 层底 1.85 留 0.25）
    box(ax, 0.45, 0.90, 12.30, 0.70, LIGHT4, C4, lw=1.5)
    txt(ax, 0.65, 1.35, "三条工程红线：隔爆面与障碍物净距 IIA 10 / IIB 30 / IIC 40 mm（GB 3836.15-2024 7.1.2 强制）",
        size=8.6, color=C4, weight="bold", ha="left")
    txt(ax, 0.65, 1.08, "补光须封装于 d 腔（GB/T 3836.22-2023）；普通 PoE 不得暴露于危险区；隔爆面不得涂漆或缠生料带",
        size=8.2, color=MUTED, ha="left")

    footer(ax, "依据：GB 3836.15/16-2024、GB 50058-2014、GB/T 3836.1/.2/.22/.31-2021、GB 50257-2014、矿安〔2022〕123 号")
    save(fig, "arch-system.png")


# ============================================================
# 图2：四种防爆型式的能量边界 + 障碍物最小净距
# ============================================================
def fig2_explosion_protection():
    fig, ax = newfig()
    header(ax, "图 2  防爆型式与能量边界",
           "不同防爆型式把点燃源卡在不同层级；隔爆型还需强制预留接合面与固体障碍物净距")

    panels = [
        ("Ex db 隔爆型", "1 / 2 区 · Gb",
         "壳内元件与电火花", "允许壳内爆炸，火焰经\n接合面 L/i 冷却不传爆",
         "Ex d 格兰 + >=3 m 铠装", C5, LIGHT5),
        ("Ex ib 本安型", "1 / 2 区 · Gb",
         "低功率摄像仪与云台", "安全栅限能：Uo<=Ui\nCc<=Co-Ci · Lc<=Lo-Li",
         "本安电缆独立管线", C1, LIGHT1),
        ("Ex eb 增安型", "1 / 2 区 · Gb",
         "接线盒与端子", "爬电距离/电气间隙\n温升<=40 K · 外壳 >=IP54",
         "增安接线腔与端子", C2, LIGHT2),
        ("Ex tb 粉尘外壳", "21 / 22 区 · Db",
         "粉尘云与粉尘层", "IP6X（IIIC）防尘\n表面温度 T80°C 直接标值",
         "20/21/22 区合规接入", C3, LIGHT3),
    ]
    xs = [0.45, 3.55, 6.65, 9.75]
    pw = 3.00
    for (title, sub, top, mid, bot, col, fc), x in zip(panels, xs):
        # 面板外框 y=2.25~6.85
        box(ax, x, 2.25, pw, 4.60, "#FAFBFD", col, lw=1.5)
        txt(ax, x + pw / 2, 6.52, title, size=10.6, weight="bold", color=col)
        txt(ax, x + pw / 2, 6.15, sub, size=8.6, color=MUTED)
        # 危险区侧
        box(ax, x + 0.18, 5.15, pw - 0.36, 0.78, fc, col, lw=1.2)
        txt(ax, x + pw / 2, 5.54, top, size=9.0, weight="bold", color=col)
        # 边界核心（高亮）
        box(ax, x + 0.18, 3.55, pw - 0.36, 1.32, fc, col, lw=1.8)
        txt(ax, x + pw / 2, 4.48, "能量/点燃边界", size=8.4, color=MUTED)
        txt(ax, x + pw / 2, 3.95, mid, size=8.6, weight="bold", color=INK)
        # 非危险区侧
        box(ax, x + 0.18, 2.45, pw - 0.36, 0.78, LIGHT2, C2, lw=1.2)
        txt(ax, x + pw / 2, 2.84, bot, size=8.9, weight="bold", color=C2)
        # 竖向箭头
        arrow(ax, x + pw / 2, 5.15, x + pw / 2, 4.87, color=col, lw=1.4)
        arrow(ax, x + pw / 2, 3.55, x + pw / 2, 3.23, color=C2, lw=1.4)

    # 障碍物净距强制条
    txt(ax, W / 2, 1.98, "平面隔爆接合面与固体障碍物最小净距（GB 3836.15-2024 表 11，强制）",
        size=9.6, weight="bold", color=C4)
    for label, gas, x, fc in [
        ("IIA >= 10 mm", "丙烷 / 乙醇 / 汽油", 0.45, LIGHT1),
        ("IIB >= 30 mm", "乙烯 / 硫化氢 / 焦炉煤气", 4.65, LIGHT3),
        ("IIC >= 40 mm", "氢气 / 乙炔 / 二硫化碳", 8.85, LIGHT4),
    ]:
        box(ax, x, 1.12, 3.90, 0.68, fc, C4, lw=1.4)
        txt(ax, x + 1.95, 1.55, label, size=9.8, weight="bold", color=C4)
        txt(ax, x + 1.95, 1.27, gas, size=8.2, color=MUTED)

    footer(ax, "依据：GB 3836.15-2024 6.4.5/6.4.6/7.1.2/7.3.1.2、GB/T 3836.1/.2/.3/.4/.31-2021、GB 50058-2014 表 5.2.2-1")
    save(fig, "explosion-protection.png")


# ============================================================
# 图3：选型与全周期合规闭环
# ============================================================
def fig3_compliance_flow():
    fig, ax = newfig()
    header(ax, "图 3  防爆摄像机选型与全周期合规闭环",
           "先划场所再定证书，最后把安装实测与初始/周期检查写进交付台账")

    # 上排 3 步（y=5.65，h=1.15）
    top_steps = [
        ("S1 划区域与 EPL", "0/1/2 或 20/21/22 区\nGa/Gb/Gc 或 Da/Db/Dc", C1, LIGHT1),
        ("S2 定级别与组别", "取全部可燃物最高等级\nIIA/IIB/IIC · T1~T6 · 粉尘温度", C3, LIGHT3),
        ("S3 核证书三件套", "防爆合格证 + CCC\n煤矿加 MA · 逐字核「X」条件", C5, LIGHT5),
    ]
    # 下排 3 步（y=3.25，h=1.15）
    bot_steps = [
        ("S4 核引入与净距", "格兰 >=5 扣 · 铠装双夹紧\n障碍物 >=10/30/40 mm", C3, LIGHT3),
        ("S5 初始检查", "试运行前由防爆专业资质机构\n执行并出报告（GB 3836.16 5.1.1）", C1, LIGHT1),
        ("S6 周期检查", "固定式装置 <=3 年一次\n开盖后复核接合面与力矩", C2, LIGHT2),
    ]
    xs = [0.45, 4.65, 8.85]
    bw = 3.90
    for (title, sub, col, fc), x in zip(top_steps, xs):
        box(ax, x, 5.65, bw, 1.15, fc, col, lw=1.5)
        txt(ax, x + bw / 2, 6.44, title, size=10.0, weight="bold", color=col)
        txt(ax, x + bw / 2, 5.98, sub, size=8.6, color=INK)
    for (title, sub, col, fc), x in zip(bot_steps, xs):
        box(ax, x, 3.25, bw, 1.15, fc, col, lw=1.5)
        txt(ax, x + bw / 2, 4.04, title, size=10.0, weight="bold", color=col)
        txt(ax, x + bw / 2, 3.58, sub, size=8.6, color=INK)

    # 上排横向箭头 + 折返到下排（S3 右侧绕行到 S4 左侧，避免穿框）
    arrow(ax, 4.35, 6.22, 4.65, 6.22, color=C1, lw=1.8)
    arrow(ax, 8.55, 6.22, 8.85, 6.22, color=C1, lw=1.8)
    # 从 S3 底部向下到中间汇流，再向左到 S4 顶部
    ax.plot([10.80, 10.80, 2.40, 2.40], [5.65, 5.08, 5.08, 4.40],
            color=C5, lw=1.6, zorder=4)
    # 真正向下的箭头段（落在 S4 顶边 4.40）
    arrow(ax, 2.40, 5.08, 2.40, 4.40, color=C5, lw=1.6)
    # 下排横向箭头
    arrow(ax, 4.35, 3.82, 4.65, 3.82, color=C1, lw=1.8)
    arrow(ax, 8.55, 3.82, 8.85, 3.82, color=C1, lw=1.8)
    # S6 回环到 S4（提示周期性）：在底部 y=2.75 走线
    ax.plot([10.80, 10.80, 2.40, 2.40], [3.25, 2.72, 2.72, 3.05],
            color=C2, lw=1.4, ls="--", zorder=4)
    arrow(ax, 2.40, 2.72, 2.40, 3.05, color=C2, lw=1.4, ls="--")
    txt(ax, 6.60, 2.48, "周期性复核 / 失爆即停机整改", size=8.4, color=C2, stroke=True)

    # 底部黄色提示框（y=1.05~1.95）
    box(ax, 0.45, 1.05, 12.30, 0.90, LIGHT4, C4, lw=1.5)
    txt(ax, 0.65, 1.68, "一票否决项（任一项不满足即不得投用）：",
        size=9.2, color=C4, weight="bold", ha="left")
    txt(ax, 0.65, 1.34, "证书与铭牌不符 / 隔爆面净距不足 / 格兰或堵头非认证型号 / 普通 PoE 直接进危险区 / 补光外挂 / 缺初始检查报告",
        size=8.4, color=INK, ha="left")

    footer(ax, "依据：GB 3836.15-2024 第 8 条、GB 3836.16-2024 5.1.1/5.4.2/5.4.3、GB 50257-2014、GB 50058-2014 5.2.3")
    save(fig, "compliance-flow.png")


if __name__ == "__main__":
    fig1_arch()
    fig2_explosion_protection()
    fig3_compliance_flow()
