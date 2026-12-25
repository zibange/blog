# -*- coding: utf-8 -*-
"""机房动力环境监控主机产品综述 —— 三张矢量示意图（可复现脚本）

图序严格按正文出现顺序：
  图1 arch-system     系统架构：现场信号与智能设备 -> 主机六段 -> 监控中心与告警出口（1.4）
  图2 alarm-budget    告警时延预算（10 s 红线）与断网缓存容量对照（3.4）
  图3 scene-topology  五类典型场景「痛点 -> 配置 -> 价值」骨架（五）

布局纪律（见 content-factory §7.3 配图避坑清单）：
  - 全画布只用一个 axes（数据坐标 0~W, 0~H），绝不混用 add_axes 的比例坐标；
  - savefig 不加 bbox_inches="tight"，避免裁剪错位；
  - 框宽按最长一行字数反推（字号 8.8 时 1 个中文字约占 0.12 数据单位）；
  - 先定各区块 top/bottom 与块间距（>=0.35），再分配块内行位；
  - 全局字体 Microsoft YaHei，戒用无字形符号（↔ / ✓ / ₂ / ≪），温度写 °C。

Python 教学要点：
  - matplotlib.use("Agg")：无界面后端，必须在 import pyplot 之前调用；
  - os.path.dirname(os.path.abspath(__file__))：用 __file__ 定位脚本目录，
    保证从任意工作目录执行都能把图片写到同一位置；
  - zip(list_a, list_b)：把「数据」与「坐标」两个等长序列逐项配对，
    循环布局时最清晰的写法；
  - math.log10：把跨 5 个数量级的缓存容量（0.02 MB ~ 2.07 GB）压到同一条横轴上；
  - FancyBboxPatch / FancyArrowPatch：分别用于圆角框与带箭头连线；
  - path_effects.withStroke：给压在色块上的文字加白色描边，保证可读；
  - 列表推导式 [(x, y) for ...] 与 enumerate 配合，避免手写重复坐标。
"""
import math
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
C1 = "#1F6FEB"   # 主蓝（采集 / 数据上行）
C2 = "#0E9F6E"   # 绿（合规 / 达标）
C3 = "#E8833A"   # 橙（告警 / 时延预算）
C4 = "#C2410C"   # 深橙（红线 / 边界）
C5 = "#7C3AED"   # 紫（判定 / 收敛 / 安全）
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
        t.set_path_effects([pe.withStroke(linewidth=3.0, foreground="white")])
    return t


def arrow(ax, x1, y1, x2, y2, color=C1, lw=1.5, ls="-"):
    """画一条带箭头的连线；ls='--' 表示虚线（用于边界/控制链路）。"""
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
# 图1：系统架构 —— 现场信号 + 主机六段 + 监控中心与告警出口
# ============================================================
def fig1_arch():
    fig, ax = newfig()
    header(ax, "图 1  机房动力环境监控主机系统架构",
           "YD/T 1363 五级体系中的 SU 节点：异构信号归一、10 s 内上送、断网缓存补发、受限联动")

    # ---- 三列标题（y=7.22，与副标题 y=7.52 留 0.30，首行框顶 ≤6.92 不压字）----
    txt(ax, 1.90, 7.22, "现场信号与智能设备", size=11.0, weight="bold", color=C1)
    txt(ax, 6.10, 7.22, "动环监控主机（SU）", size=11.0, weight="bold", color=C5)
    txt(ax, 10.85, 7.22, "监控中心与告警出口", size=11.0, weight="bold", color=C2)

    # ---- 左列：四类现场输入（x=0.40, w=3.00；框间留 0.45）----
    left_items = [
        ("市电 / 配电 / UPS", "DI 遥信 + AI 电量 + 协议", C1),
        ("蓄电池 108 节", "2V 单体专用巡检（±5 mV）", C1),
        ("精密空调 / 冷水 / 新风", "Modbus / SNMP 状态与能耗", C3),
        ("漏水绳 / 温湿度 / 门禁", "AI + DI + E 接口（只读）", C2),
    ]
    left_ys = [5.96, 4.86, 3.76, 2.66]
    for (name, sub, col), y in zip(left_items, left_ys):
        box(ax, 0.40, y, 3.00, 0.88, "#EFF5FF", col, lw=1.3)
        txt(ax, 1.90, y + 0.58, name, size=9.2, weight="bold", color=INK)
        txt(ax, 1.90, y + 0.24, sub, size=8.0, color=MUTED)
        arrow(ax, 3.42, y + 0.44, 3.78, y + 0.44, color=col, lw=1.5)

    # 左列底部防雷/隔离注释框
    box(ax, 0.40, 1.30, 3.00, 1.02, "#FFF7EE", C3, lw=1.2, ls="--")
    txt(ax, 1.90, 1.96, "防雷与隔离边界", size=9.0, weight="bold", color=C4)
    txt(ax, 1.90, 1.62, "电源口 5 kA / 通信口 2 kA", size=8.0, color=MUTED)
    txt(ax, 1.90, 1.44, "跨楼栋光纤或 2.5 kV 隔离", size=8.0, color=MUTED)

    # ---- 中列：主机大框 + 六段（x=3.78, w=4.66；顶 6.72，底 1.30）----
    box(ax, 3.78, 1.30, 4.66, 5.42, "#F7F5FF", C5, lw=1.8, r=0.22)
    segs = [
        ("1  电源与防雷段", "双路 UPS 供电 / 5 kA 防护", C4),
        ("2  调理与隔离段", "光耦 DI / 隔离 AI / 量程分档", C3),
        ("3  采集与协议段", "YD/T 1363.3 归一 / 事件上送", C1),
        ("4  判定与收敛段", "门限去抖 / 四级告警 / 根因树", C5),
        ("5  存储与补发段", "实时库 + 断网缓存 + 主动补发", C5),
        ("6  上行与联动段", "B 接口上行 / 容错拦截 DO", C2),
    ]
    seg_top = 6.42
    seg_h = 0.68
    step = 0.81  # 先定 bh=0.68 与间隙 0.13，再反推 step，避免末框压底
    for i, (name, sub, col) in enumerate(segs):
        y = seg_top - (i + 1) * seg_h - i * (step - seg_h)
        box(ax, 4.00, y, 4.22, seg_h, "#FFFFFF", col, lw=1.2, r=0.12)
        txt(ax, 4.16, y + 0.47, name, size=8.9, weight="bold", color=col, ha="left")
        txt(ax, 4.16, y + 0.18, sub, size=7.9, color=MUTED, ha="left")
        if i < len(segs) - 1:
            arrow(ax, 6.11, y - 0.02, 6.11, y - 0.11, color=CGREY, lw=1.1)

    # 主机内部底注（六段顺序即数据流向，不再叠加竖箭头，避免穿框边）
    txt(ax, 6.11, 1.56, "SM 采集层 + SU 汇聚层（MTBF >=100 000 h）", size=8.2, color=MUTED)

    # ---- 右列：上行出口（x=8.88, w=3.92；首行顶 6.91 < 列标题 7.22）----
    right_items = [
        ("SS / LSC / SC 监控中心", "B 接口汇接 / 拓扑与报表", 5.96, 0.95, C1),
        ("分级外呼与派单", "短信 / 电话 / APP / 工单闭环", 4.76, 0.95, C3),
        ("本地显示与运维", "声光提示 / 报表 / 校时", 3.56, 0.95, C2),
    ]
    for name, sub, y, h, col in right_items:
        box(ax, 8.88, y, 3.92, h, "#EFF5FF", col, lw=1.3)
        txt(ax, 10.84, y + 0.62, name, size=9.2, weight="bold", color=INK)
        txt(ax, 10.84, y + 0.28, sub, size=8.0, color=MUTED)

    # 主机上行箭头（走右列框中间高度，不穿框）
    arrow(ax, 8.46, 6.43, 8.86, 6.43, color=C1, lw=1.8)
    arrow(ax, 8.46, 5.23, 8.86, 5.23, color=C3, lw=1.8)

    # 右列底部红框：不越界边界
    box(ax, 8.88, 1.30, 3.92, 1.94, "#FFF1F0", C4, lw=1.4, ls="--")
    txt(ax, 10.84, 2.92, "不越界边界（8.2.2 / 7.5.3）", size=9.0, weight="bold", color=C4)
    txt(ax, 10.84, 2.56, "火警强切归消防联动控制器", size=8.2, color=INK)
    txt(ax, 10.84, 2.26, "空调 / UPS 自控留在本机", size=8.2, color=INK)
    txt(ax, 10.84, 1.96, "DO 仅白名单 + 错误命令拒绝", size=8.2, color=INK)
    txt(ax, 10.84, 1.62, "仅接收火警干接点做提示", size=8.0, color=MUTED)
    arrow(ax, 8.46, 2.22, 8.86, 2.22, color=C4, lw=1.4, ls="--")

    footer(ax, "依据：YD/T 1363.1-2023（6.3.4 / 7.5.3 / 8.1.2 / 8.2）、GB 50462-2024 第 10 章、GB/T 51409-2020 3.0.8；工程结构示意")
    save(fig, "arch-system.png")


# ============================================================
# 图2：告警时延预算（10 s 红线）+ 断网缓存容量对照
# ============================================================
def fig2_alarm_budget():
    fig, ax = newfig()
    header(ax, "图 2  端到端告警时延预算与断网缓存容量对照",
           "左：YD/T 1363.1-2023 的 10 s 红线如何分配；右：320 点 / 200 性能量下的缓存容量量级")

    # ---------- 左面板：时延预算 ----------
    txt(ax, 3.55, 7.02, "① 端到端告警时延预算（x 轴 0~10 s）", size=10.4, weight="bold", color=C4)
    x0, x1 = 1.55, 6.55
    scale = (x1 - x0) / 10.0  # 每 1 s 占 0.50 数据单位

    # 10 s 红线整条
    box(ax, x0, 6.02, x1 - x0, 0.56, "#FFF1F0", C4, lw=1.4, r=0.10)
    txt(ax, (x0 + x1) / 2, 6.30, "规范红线 10 s（SU 监测到反应到上一级监控中心）",
        size=8.6, weight="bold", color=C4)

    # 本方案 2.5 s
    box(ax, x0, 5.02, 2.5 * scale, 0.56, "#E6F7F0", C2, lw=1.4, r=0.10)
    txt(ax, x0 + 2.5 * scale / 2, 5.30, "2.5 s", size=9.0, weight="bold", color=C2)
    txt(ax, x0 + 2.5 * scale + 0.18, 5.30, "本方案：余量 7.5 s（可容忍一次重传）",
        size=8.4, color=INK, ha="left", stroke=True)

    # 五段明细：放大到 x0..x1 对应 0..2.5 s
    detail_scale = (x1 - x0) / 2.5
    segs = [
        ("传感器响应", 0.5, C1),
        ("DI 去抖", 0.3, C2),
        ("主机判定收敛", 0.4, C5),
        ("上行排队", 0.3, C3),
        ("专线上传", 1.0, C4),
    ]
    txt(ax, 3.55, 4.32, "五段明细（放大口径：满宽 = 2.5 s）", size=8.8, weight="bold", color=MUTED)
    cx = x0
    for name, sec, col in segs:
        w = sec * detail_scale
        box(ax, cx, 3.62, w, 0.52, col, col, lw=1.0, r=0.06, alpha=0.85)
        txt(ax, cx + w / 2, 3.88, f"{sec:.1f}", size=8.2, weight="bold", color="#FFFFFF")
        cx += w

    # 五段图例：两行两列 + 末项，避免按字数递推堆一行
    legend = [("传感器响应 0.5 s", C1), ("DI 去抖 0.3 s", C2), ("主机判定收敛 0.4 s", C5),
              ("上行排队 0.3 s", C3), ("专线上传 1.0 s", C4)]
    for i, (label, col) in enumerate(legend):
        lx = 1.55 + (i % 2) * 2.55
        ly = 3.05 - (i // 2) * 0.50
        box(ax, lx, ly - 0.08, 0.22, 0.20, col, col, lw=0.8, r=0.03)
        txt(ax, lx + 0.32, ly + 0.02, label, size=8.4, color=INK, ha="left")

    box(ax, 0.55, 1.12, 6.15, 0.62, "#FFF7EE", C3, lw=1.2, r=0.12)
    txt(ax, 3.62, 1.43, "反例：紧急遥信塞进 3.0 s 轮询队列 -> 单队列就吃掉 10 s 预算 30%",
        size=8.4, color=C4, weight="bold")

    # ---------- 右面板：断网缓存容量（对数横轴）----------
    txt(ax, 10.00, 7.02, "② 断网缓存容量对照（对数轴，MB）", size=10.4, weight="bold", color=C1)
    bx0, bx1 = 8.60, 12.65
    log_min, log_max = -2.0, 3.5  # 0.01 MB ~ 3162 MB

    def logx(mb):
        """把 MB 数值映射到对数横轴坐标。"""
        return bx0 + (math.log10(mb) - log_min) / (log_max - log_min) * (bx1 - bx0)

    bars = [
        ("SM 底线\n500 条", 0.02, "2.5 min 写满", C4),
        ("断网 4 h\n48 000 条", 1.92, "主动补发", C3),
        ("SU 7 天\n约 200 万条", 80.6, "报批稿口径", C1),
        ("平台 6 个月\n约 2.07 GB", 2070, "等保三级", C2),
    ]
    bar_ys = [5.92, 4.72, 3.52, 2.32]
    for (label, mb, tag, col), y in zip(bars, bar_ys):
        txt(ax, 8.42, y + 0.30, label, size=8.2, color=INK, ha="right")
        w = logx(mb) - bx0
        box(ax, bx0, y, w, 0.58, col, col, lw=1.0, r=0.08, alpha=0.88)
        # 宽条把标签放在条内右对齐（白字），避免贴近画布右缘被裁切
        if w > 1.6:
            txt(ax, bx0 + w - 0.10, y + 0.30, tag, size=8.0, color="#FFFFFF",
                weight="bold", ha="right")
        else:
            txt(ax, bx0 + w + 0.08, y + 0.30, tag, size=8.0, color=col, ha="left", stroke=True)

    # 对数刻度网格与标签（在条形下方，不与条形相交）
    for v, s in [(0.01, "0.01"), (0.1, "0.1"), (1, "1"), (10, "10"), (100, "100"), (1000, "1000")]:
        xx = logx(v)
        ax.plot([xx, xx], [1.86, 6.62], color=GRID, lw=0.8, zorder=1)
        txt(ax, xx, 1.70, s, size=7.6, color=MUTED)
    txt(ax, (bx0 + bx1) / 2, 1.38, "本地缓存容量（MB，对数刻度）", size=8.2, color=MUTED)

    box(ax, 7.05, 1.02, 5.75, 0.26, "#EFF5FF", C1, lw=0.0, r=0.04)
    txt(ax, 9.92, 1.15, "500 条只是 SM 最低线；SU 应按天数 x 条数双上限配置", size=8.0, color=C1)

    footer(ax, "依据：YD/T 1363.1-2023 6.3.4 / 6.4.2、YD/T 1363.1-2014 7.5.4、YD/T 5027-202X 报批稿、GB/T 22239-2019；演示估算")
    save(fig, "alarm-budget.png")


# ============================================================
# 图3：五类典型场景「痛点 -> 配置 -> 价值」骨架
# ============================================================
def fig3_scene():
    fig, ax = newfig()
    header(ax, "图 3  五类典型场景「痛点 -> 配置 -> 价值」骨架",
           "同一台主机按监控范围、上行链路与冗余等级做配置裁剪，不改变 10 s 告警与不越界两条底线")

    # 列标题 y=7.02
    txt(ax, 1.48, 7.02, "场景", size=10.4, weight="bold", color=C1)
    txt(ax, 4.38, 7.02, "现场痛点", size=10.4, weight="bold", color=C3)
    txt(ax, 9.50, 7.02, "动环主机配置 -> 交付价值", size=10.4, weight="bold", color=C2)

    rows = [
        ("企业 B 级机房", "市电 / UPS / 空调各报各的，\n一次闪断收到 20 余条短信",
         "320 点一体化主机 + 根因收敛 + 分级外呼\n-> 180 条原始事件收敛为 1 张根因工单", C1),
        ("通信枢纽局站", "多厂家协议杂，\n需五级汇接与传输双路由",
         "SM 按 YD/T 1363.3 归一 + SU 双上行 + 断网补发\n-> 遥控/遥信 100% 正确，割接 4 h 零缺口", C2),
        ("A 级数据中心", "关键监控节点不容单点失效，\nPUE 要可计量",
         "双机分机柜热备 + 三级计量 + 等保三级审计\n-> 可用度 99.9955%，PUE 误差收窄至 1.41%", C5),
        ("边缘无人值守站", "无专线、供电不稳、\n雷击与地电位差大",
         "4G 备份 + 宽温 + 防雷隔离 + 本地长缓存\n-> 断网数小时趋势不丢，恢复后主动补发", C3),
        ("医院 / 金融改造", "老设备无协议口，\n消防与安防体系独立",
         "干接点 + 变送器补采 + E 接口纳入门禁\n-> 不停业务纳管，火警只接收不代控", C4),
    ]
    # 先定卡高 0.98 与间距 0.18，再反推 5 张卡底边（首卡顶 6.68，末卡底 1.06）
    card_h, gap = 0.98, 0.18
    bottoms = [5.70 - i * (card_h + gap) for i in range(5)]

    for (scene, pain, cfg, col), y in zip(rows, bottoms):
        box(ax, 0.45, y, 2.05, card_h, "#EFF5FF", col, lw=1.3, r=0.14)
        txt(ax, 1.48, y + card_h / 2, scene, size=9.2, weight="bold", color=INK)
        box(ax, 2.62, y, 3.50, card_h, "#FFF7EE", C3, lw=1.0, r=0.14)
        txt(ax, 4.37, y + card_h / 2, pain, size=8.3, color=INK)
        box(ax, 6.24, y, 6.51, card_h, "#F2FBF7", C2, lw=1.0, r=0.14)
        txt(ax, 9.49, y + card_h / 2, cfg, size=8.2, color=INK)
        arrow(ax, 2.50, y + card_h / 2, 2.60, y + card_h / 2, color=CGREY, lw=1.2)
        arrow(ax, 6.12, y + card_h / 2, 6.22, y + card_h / 2, color=CGREY, lw=1.2)

    footer(ax, "依据：GB 50174-2017 11.2、GB 50462-2024 第 10 章、GB/T 51409-2020、YD/T 1363.1-2023；场景为工程配置示意")
    save(fig, "scene-topology.png")


if __name__ == "__main__":
    fig1_arch()
    fig2_alarm_budget()
    fig3_scene()
