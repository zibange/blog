# -*- coding: utf-8 -*-
"""视频结构化分析服务器产品综述 —— 三张矢量示意图（可复现脚本）

图序严格按正文出现顺序：
  图1 arch-system          系统架构（四层 + 六段解析链 + 双向接口）（1.4）
  图2 throughput-triangle  解析吞吐—入库—检索三重约束（3.4）
  图3 scene-topology       六类典型场景共用骨架（五）

布局纪律（见 content-factory §7.3 配图避坑清单）：
  - 全画布只用一个 axes（数据坐标 0~W, 0~H），绝不混用 add_axes 的比例坐标；
  - savefig 不加 bbox_inches="tight"，避免裁剪错位；
  - 框宽按最长一行字数反推（字号 8.4 时 1 个中文字约占 0.115 数据单位）；
  - 先定各区块 top/bottom 与块间距（>=0.35），再分配块内行位；
  - 全局字体 Microsoft YaHei，戒用 Microsoft YaHei 无字形的符号（↔ / ✓ / ₂ / ℃）。

Python 教学要点：
  - matplotlib.use("Agg")：无界面后端，必须在 import pyplot 之前调用；
  - os.path.dirname(os.path.abspath(__file__))：用 __file__ 定位脚本目录，
    保证从任何工作目录执行都能把图片写到正确位置；
  - zip(list_a, list_b)：把「数据」与「坐标」两个等长序列逐项配对，
    是循环布局时最清晰的写法；
  - FancyBboxPatch / FancyArrowPatch：分别用于圆角框与带箭头连线；
  - 元组解包 for (name, desc, col, fc), x in zip(cards, xs)：
    同时拿到卡片内容列表与横坐标列表，避免手写下标出错。
"""
import os
import matplotlib

matplotlib.use("Agg")  # 无界面后端：必须在 import pyplot 之前设置
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False

OUT = os.path.dirname(os.path.abspath(__file__))
W, H = 13.2, 8.6

# ---- light 主题配色（浅底深字）----
BG = "#FFFFFF"
INK = "#1F2933"
MUTED = "#5A6570"
GRID = "#E3E8EE"
C1 = "#1F6FEB"   # 主蓝（采集接入 / 数据）
C2 = "#0E9F6E"   # 绿（解析引擎 / 入库）
C3 = "#E8833A"   # 橙（吞吐 / 算力）
C4 = "#C2410C"   # 深橙（合规 / 代价）
C5 = "#7C3AED"   # 紫（视图库与检索 / 调度）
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
        ha="center", va="center", zorder=6):
    """统一字体与字号的文本绘制函数，避免每处重复设置 fontfamily。"""
    ax.text(x, y, s, fontsize=size, color=color, weight=weight,
            ha=ha, va=va, zorder=zorder, fontfamily="Microsoft YaHei")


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
# 图1：系统架构 —— 四层 + 六段解析链 + 双向接口
# ============================================================
def fig_arch():
    fig, ax = newfig()
    header(ax, "图1  视频结构化分析服务器系统架构",
           "接入 -> 调度 -> 六段解析 -> 视图库入库；分析接口与数据服务接口双向对接应用平台")

    # 上部四层主体：顶边 7.25，底边 5.30，高 1.95
    # ① 采集接入层
    box(ax, 0.30, 5.30, 2.20, 1.95, "#EFF6FF", C1, lw=1.5)
    txt(ax, 1.40, 6.98, "① 采集接入层", size=10.0, weight="bold", color=C1)
    for i, line in enumerate(["实时流 GB28181/RTSP", "离线文件 MP4/AVI", "H.264/H.265 CIF~4K", "画质 >=GB 50198 四级"]):
        txt(ax, 1.40, 6.55 - i * 0.35, line, size=8.0, color=INK)

    # ② 解析调度层
    box(ax, 2.80, 5.30, 2.35, 1.95, "#F5F3FF", C5, lw=1.5)
    txt(ax, 3.97, 6.98, "② 解析调度层", size=10.0, weight="bold", color=C5)
    for i, line in enumerate(["任务解析与优先级", "通道/时段/算法编排", "队列限速与断点续跑", "状态回传与日志"]):
        txt(ax, 3.97, 6.55 - i * 0.35, line, size=8.0, color=INK)

    # ③ 解析引擎层（本篇主角，内部六段流水线两行三列）
    box(ax, 5.45, 5.30, 4.35, 1.95, "#F0FDF6", C2, lw=1.7)
    txt(ax, 7.62, 6.98, "③ 解析引擎层（本篇主角）", size=10.0, weight="bold", color=C2)
    stages = ["硬解抽帧", "图像增强", "目标检测", "跨帧跟踪", "属性识别", "特征提取"]
    # 两行三列：每个小框宽 1.24、高 0.48，横向间隙 0.16
    sw, sh, gx = 1.24, 0.48, 0.16
    sx0 = 5.68
    for i, s in enumerate(stages):
        row, col = divmod(i, 3)  # divmod 同时得到商（行）与余数（列）
        x = sx0 + col * (sw + gx)
        y = 6.20 if row == 0 else 5.56
        box(ax, x, y, sw, sh, "#FFFFFF", C2, lw=1.1, r=0.10)
        txt(ax, x + sw / 2, y + sh / 2, s, size=8.6, weight="bold", color=C2)
        if col < 2:
            arrow(ax, x + sw + 0.01, y + sh / 2, x + sw + gx - 0.01, y + sh / 2,
                  color=CGREY, lw=1.0)

    # ④ 视图库与应用层
    box(ax, 10.10, 5.30, 2.80, 1.95, "#FFF7ED", C3, lw=1.5)
    txt(ax, 11.50, 6.98, "④ 视图库与应用", size=10.0, weight="bold", color=C3)
    for i, line in enumerate(["人/车/物/事件对象", "属性与向量索引", "应用平台与授权", "跨部门共享交换"]):
        txt(ax, 11.50, 6.55 - i * 0.35, line, size=8.0, color=INK)

    # 主链路箭头（水平，y=6.25）
    arrow(ax, 2.50, 6.25, 2.80, 6.25, color=C1, lw=1.8)
    arrow(ax, 5.15, 6.25, 5.45, 6.25, color=C5, lw=1.8)
    arrow(ax, 9.80, 6.25, 10.10, 6.25, color=C2, lw=2.0)

    # 底部左：六大类分析能力与国标指标
    box(ax, 0.45, 1.05, 6.05, 3.65, "#F0FDF6", C2, lw=1.4)
    txt(ax, 3.47, 4.38, "六大类分析能力（GB/T 46344.2-2025）", size=10.0, weight="bold", color=C2)
    left_lines = [
        "目标检测：误检 <=10% 时 >=90%（人 >40x80 px、车 >120x120 px）",
        "属性识别：携带 >=80%、佩戴 >=70%、号牌日 >=90% 夜 >=80%",
        "数量分析：区域流量、密度分档",
        "事件检测：绊线/徘徊/逆行 >=95%；遗留/移除 >=90%",
        "特征提取：128/256/512 维向量，支撑以图搜图",
        "目标比对：1:1 与目标库比对（敏感功能按法规裁剪）",
    ]
    for i, line in enumerate(left_lines):
        txt(ax, 0.75, 3.95 - i * 0.45, line, size=8.2, color=INK, ha="left")

    # 底部右：三类检索与合规边界
    box(ax, 6.80, 1.05, 5.95, 3.65, "#FEF2F2", C4, lw=1.4, ls="--")
    txt(ax, 9.77, 4.38, "三类检索与合规边界", size=10.0, weight="bold", color=C4)
    right_lines = [
        "属性检索：10^6 内精确 <=1 s，组合 <=3 s，并发 >=20",
        "以图搜图：10^5 内 <=5 s，mAP@20 >=70%",
        "事件检索：绊线、徘徊、逆行、物品遗留等",
        "接口：GB/T 46363 72 类公共资源 / GB/T 46700",
        "799 号令：视频 >=30 日；日志 >=6 / >=12 个月",
        "GB 35114 C 级：解析服务器内存是唯一明文节点",
    ]
    for i, line in enumerate(right_lines):
        txt(ax, 7.10, 3.95 - i * 0.45, line, size=8.2, color=INK, ha="left")

    # 双向接口控制箭头（从底部两框上指解析层，说明接口与合规回控）
    arrow(ax, 3.97, 4.72, 3.97, 5.28, color=C5, lw=1.3, ls="--")
    arrow(ax, 9.77, 4.72, 9.77, 5.28, color=C4, lw=1.3, ls="--")

    footer(ax, "依据 GB/T 46344.1~.5-2025、GB/T 46361/46362/46363-2025、GB/T 28181-2022、国务院令799号绘制（示意图）")
    save(fig, "arch-system.png")


# ============================================================
# 图2：解析吞吐—入库—检索三重约束
# ============================================================
def fig_triangle():
    fig, ax = newfig()
    header(ax, "图2  解析吞吐、入库与检索的三重约束",
           "三者共同框出「可交付规模」，任一环被忽略都会在实际验收时暴露")

    # 三角三个顶点框：顶框 y=5.85~7.15，下两框 y=3.20~4.50，底部框顶 2.75 -> 留 0.45 间隙
    tri = [
        (6.60, 6.50, "解析吞吐", "0.88 TFLOP/s/路\n70 TOPS 有效 -> 79.5 路/卡", C3, "#FFF7ED"),
        (2.05, 3.85, "入库写入", "2000 万目标/天\n24 GB 元数据 + 1.2 TB 图片/天", C2, "#F0FDF6"),
        (11.15, 3.85, "检索时限", "10^6 精确 <=1 s / 组合 <=3 s\n以图搜图 <=5 s", C4, "#FEF2F2"),
    ]
    for cx, cy, name, desc, col, fc in tri:
        bw = 3.30
        box(ax, cx - bw / 2, cy - 0.65, bw, 1.30, fc, col, lw=1.6)
        txt(ax, cx, cy + 0.34, name, size=11.0, weight="bold", color=col)
        for j, line in enumerate(desc.split("\n")):
            txt(ax, cx, cy - 0.02 - j * 0.34, line, size=8.2, color=INK)

    # 三角虚线连接（语义：相互约束）
    arrow(ax, 5.20, 5.85, 3.25, 4.50, color=CGREY, lw=1.3, ls="--")
    arrow(ax, 8.00, 5.85, 9.95, 4.50, color=CGREY, lw=1.3, ls="--")
    arrow(ax, 3.72, 3.85, 9.48, 3.85, color=CGREY, lw=1.3, ls="--")

    # 中心结论框（y=4.55~5.45，不与三角连线上的文字冲突）
    box(ax, 4.20, 4.55, 4.80, 0.92, "#EFF6FF", C1, lw=1.8)
    txt(ax, 6.60, 5.18, "可交付规模 = min(算力上限, 入库上限, 检索上限)",
        size=9.6, weight="bold", color=C1)
    txt(ax, 6.60, 4.80, "1000 路实时需 13 卡；离线回溯工期由读带宽决定",
        size=8.2, color=INK)

    # 底部左：算力与读带宽两笔账
    box(ax, 0.55, 1.05, 5.95, 1.70, "#F5F3FF", C5, lw=1.4)
    txt(ax, 3.52, 2.47, "算力与 I/O 账（算例 1 / 6）", size=9.8, weight="bold", color=C5)
    txt(ax, 3.52, 2.11, "N = eta*C / (f*(Mdet+k*Mattr)*2e-3)", size=8.6, color=INK)
    txt(ax, 3.52, 1.76, "648 TB / 2 GB/s = 3.75 天 > 16 倍速解析 1.88 天",
        size=8.2, color=INK)
    txt(ax, 3.52, 1.42, "回溯工期 = max(算力耗时, 存储读耗时)", size=8.0, color=MUTED)

    # 底部右：检索与误检率两笔账
    box(ax, 6.80, 1.05, 5.95, 1.70, "#FFF7ED", C3, lw=1.4)
    txt(ax, 9.77, 2.47, "检索与误检账（算例 3 / 4 / 9）", size=9.8, weight="bold", color=C3)
    txt(ax, 9.77, 2.11, "FPR = FP/(FP+TP)；10% -> 200 万误检/天",
        size=8.4, color=INK)
    txt(ax, 9.77, 1.76, "100 万 x 128 维 = 512 MB，须倒排 + ANN 索引",
        size=8.4, color=INK)
    txt(ax, 9.77, 1.42, "100 并发排队 4 s 破 3 s 红线 -> 限流 + 异步",
        size=8.0, color=MUTED)

    footer(ax, "依据 GB/T 46344.2/.4-2025 与工程基准/演示估算绘制；厂商算力与存储吞吐须以实测为准（示意图）")
    save(fig, "throughput-triangle.png")


# ============================================================
# 图3：六类场景共用骨架
# ============================================================
def fig_scene():
    fig, ax = newfig()
    header(ax, "图3  六类典型应用场景",
           "共用「全量接入 -> 集中解析 -> 视图库入库 -> 三类检索」骨架，算力与存储配比各异")

    spine = ["全量接入", "集中解析", "视图库入库", "三类检索"]
    n = len(spine)
    gap, sw = 0.22, 2.65
    total = n * sw + (n - 1) * gap
    startx = (W - total) / 2
    sy = 4.95
    for i, s in enumerate(spine):
        x = startx + i * (sw + gap)
        col = C2 if s == "集中解析" else (C5 if s == "三类检索" else C1)
        fc = "#F0FDF6" if s == "集中解析" else "#EFF6FF"
        box(ax, x, sy, sw, 0.80, fc, col, lw=1.4)
        txt(ax, x + sw / 2, sy + 0.40, s, size=10.0, weight="bold", color=col)
        if i < n - 1:
            arrow(ax, x + sw + 0.02, sy + 0.40, x + sw + gap - 0.02, sy + 0.40,
                  color=CGREY, lw=1.4)

    # 三张上排卡片：top=7.28（副标题 7.52 之上留 0.24），bottom=6.23
    top = [
        ("区县雪亮工程", "数千路跨所调阅慢", "全量解析 + 视图库级联", C1, "#EFF6FF"),
        ("交通卡口", "车牌车型分散", "号牌识别 + 以图搜图", C3, "#FFF7ED"),
        ("商圈综合体", "人流密集回溯耗时", "属性检索 + 流量统计", C5, "#F5F3FF"),
    ]
    bw, bh = 3.85, 1.05
    xs = [0.55, 4.68, 8.81]
    for (name, pain, sol, col, fc), x in zip(top, xs):
        box(ax, x, 6.23, bw, bh, fc, col, lw=1.4)
        txt(ax, x + bw / 2, 6.94, name, size=9.8, weight="bold", color=col)
        txt(ax, x + bw / 2, 6.63, pain, size=8.2, color=MUTED)
        txt(ax, x + bw / 2, 6.40, sol, size=8.2, color=INK)
        arrow(ax, x + bw / 2, 6.21, x + bw / 2, sy + 0.82, color=CGREY, lw=1.0)

    # 三张下排卡片：top=3.60，bottom=2.55
    bot = [
        ("园区周界", "长判定窗误报", "跟踪质量治理 + 事件检测", C4, "#FEF2F2"),
        ("轨道枢纽", "高并发与等保", "72 类接口 + 边界安全交互", C2, "#F0FDF6"),
        ("案事件回溯", "历史录像海量", "读带宽核算 + 倍速离线解析", C1, "#EFF6FF"),
    ]
    for (name, pain, sol, col, fc), x in zip(bot, xs):
        box(ax, x, 2.55, bw, bh, fc, col, lw=1.4)
        txt(ax, x + bw / 2, 3.26, name, size=9.8, weight="bold", color=col)
        txt(ax, x + bw / 2, 2.95, pain, size=8.2, color=MUTED)
        txt(ax, x + bw / 2, 2.72, sol, size=8.2, color=INK)
        arrow(ax, x + bw / 2, 3.62, x + bw / 2, sy + 0.02, color=CGREY, lw=1.0)

    txt(ax, W / 2, 1.80,
        "核心：先按 GB/T 46344.5 定样本集与指标，再算吞吐、入库与检索三条账",
        size=9.4, color=C4, weight="bold")
    footer(ax, "依据 GB/T 46344-2025、GB/T 46361/46362-2025、国务院令799号绘制（示意图；厂商口径未独立复现）")
    save(fig, "scene-topology.png")


if __name__ == "__main__":
    fig_arch()
    fig_triangle()
    fig_scene()
    print("all figures done")
