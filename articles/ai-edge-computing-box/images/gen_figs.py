# -*- coding: utf-8 -*-
"""AI 边缘计算终端产品综述 —— 三张矢量示意图

图序严格按正文出现顺序：
  图1 arch-system        系统架构（四层 + 五段流水线 + 双向链路）（1.5）
  图2 compute-bandwidth  算力—带宽—时延三角（三约束框出可交付路数）（3.4）
  图3 scene-topology     六类典型场景共用骨架（五）

配色、坐标系用法沿用成熟模板（见 content-factory §7.3）：
  - newfig() 把整幅画布当成一个 axes（数据坐标 0~W, 0~H），隐藏刻度与轴线；
  - 所有元素都用同一套数据坐标，绝不混用 add_axes 的图幅比例坐标；
  - 底部 footer 单独用 add_axes 固定比例（这里直接用同一 ax 的 y=0.32 数据坐标，不混 tight 裁剪）；
  - 全局字体 Microsoft YaHei；戒用 ↔ / ✓ / ≪ / ₂ / ℃ 等微软雅黑无字形字符。

Python 教学要点：
  - os.path.dirname(os.path.abspath(__file__))：脚本所在目录，用 __file__ 而非裸相对路径，
    保证从任意工作目录运行都能正确落盘。
  - matplotlib.use("Agg")：无界面后端，必须在 import pyplot 之前调用。
  - FancyBboxPatch / FancyArrowPatch：画圆角框与带箭头连线。
  - zip(layers, ys)：把「数据 + 坐标」两个等长列表逐项配对，常用于循环布局。
"""
import os
import matplotlib
matplotlib.use("Agg")  # 必须在 import pyplot 之前设置后端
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
C1 = "#1F6FEB"   # 主蓝（前端采集 / 数据）
C2 = "#0E9F6E"   # 绿（事件回传 / 合规）
C3 = "#E8833A"   # 橙（算力 / 权衡）
C4 = "#C2410C"   # 深橙（原始视频不出域 / 代价）
C5 = "#7C3AED"   # 紫（算法平台 / 中枢）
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
    p = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                       linewidth=lw, edgecolor=ec, facecolor=fc,
                       alpha=alpha, linestyle=ls, zorder=2)
    ax.add_patch(p)
    return p


def txt(ax, x, y, s, size=9.4, color=INK, weight="normal",
        ha="center", va="center", zorder=6, rotation=0):
    ax.text(x, y, s, fontsize=size, color=color, weight=weight,
            ha=ha, va=va, zorder=zorder, fontfamily="Microsoft YaHei",
            rotation=rotation)


def arrow(ax, x1, y1, x2, y2, color=C1, lw=1.5, style="-|>", ls="-"):
    p = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style,
                        mutation_scale=13, linewidth=lw, color=color,
                        connectionstyle="arc3,rad=0", zorder=5, linestyle=ls)
    ax.add_patch(p)
    return p


def header(ax, t, sub=None):
    """图标题 + 副标题。顶边控制在 ~7.6 以内，避免与其他元素冲突。"""
    txt(ax, W / 2, H - 0.52, t, size=14.0, weight="bold", ha="center")
    if sub:
        txt(ax, W / 2, H - 1.08, sub, size=9.2, color=MUTED, ha="center")


def footer(ax, s):
    """底部图注来源条。放在 y=0.32，主体内容不低于 0.75。"""
    ax.plot([0.4, W - 0.4], [0.72, 0.72], color=GRID, lw=1.0, zorder=1)
    txt(ax, 0.4, 0.35, s, size=8.0, color=MUTED, ha="left", va="center")


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, facecolor=BG, dpi=140)
    plt.close(fig)
    print("saved:", path)


# ============================================================
# 图1：系统架构 —— 四层 + 五段流水线 + 双向链路
# ============================================================
def fig_arch():
    fig, ax = newfig()
    header(ax, "图1  AI 边缘计算终端系统架构",
           "前端采集 -> 边缘推理 -> 算法平台 -> 中心应用；元数据回传，原始视频默认不出域")

    # 左侧：前端采集层（三台设备竖排）
    box(ax, 0.30, 4.55, 2.15, 2.75, "#EFF6FF", C1, lw=1.5)
    txt(ax, 1.37, 6.98, "① 前端采集层", size=10.2, weight="bold", color=C1)
    for i, (name, sub) in enumerate([("存量 IPC", "4MP / RTSP"),
                                      ("球机 / 卡口", "GB28181"),
                                      ("利旧摄像机", "不替换")]):
        y = 6.35 - i * 0.72
        box(ax, 0.50, y - 0.24, 1.75, 0.62, "#FFFFFF", CGREY, lw=1.1, r=0.12)
        txt(ax, 1.37, y + 0.02, name, size=8.8, weight="bold", color=INK)
        txt(ax, 1.37, y - 0.16, sub, size=7.6, color=MUTED)

    # 中部：边缘推理节点（五段流水线）
    box(ax, 2.85, 4.55, 5.55, 2.75, "#F0FDF6", C2, lw=1.6)
    txt(ax, 5.62, 6.98, "② 边缘推理节点（本篇主角）", size=10.2, weight="bold", color=C2)
    steps = ["解码", "预处理", "检测", "跟踪", "属性"]
    n = len(steps)
    sw, gap = 0.92, 0.14
    total = n * sw + (n - 1) * gap
    sx = 3.05 + (5.15 - total) / 2
    sy = 5.95
    for i, s in enumerate(steps):
        x = sx + i * (sw + gap)
        box(ax, x, sy, sw, 0.78, "#FFFFFF", C2, lw=1.2, r=0.12)
        txt(ax, x + sw / 2, sy + 0.39, s, size=9.2, weight="bold", color=C2)
        if i < n - 1:
            arrow(ax, x + sw + 0.01, sy + 0.39, x + sw + gap - 0.01, sy + 0.39,
                  color=CGREY, lw=1.1)
    txt(ax, 5.62, 5.52, "事件封装 -> 本地缓存 -> GB28181 / GA-T 1400 上报",
        size=8.6, color=INK, ha="center")
    txt(ax, 5.62, 5.05, "算力档 2~32 TOPS INT8  |  有效算力约为标称 30~50%",
        size=8.2, color=MUTED, ha="center")
    txt(ax, 5.62, 4.78, "T/BAX 0006.3-2025：算力>=2 TOPS / 内存>=2 GB / 存储>=8 GB",
        size=7.6, color=MUTED, ha="center")

    # 右侧：算法平台 + 中心应用
    box(ax, 8.85, 5.68, 4.05, 1.62, "#F5F3FF", C5, lw=1.5)
    txt(ax, 10.87, 6.98, "③ 算法算力平台", size=10.2, weight="bold", color=C5)
    txt(ax, 10.87, 6.58, "算法包版本 / 任务下发 / 节点保活", size=8.4, color=INK)
    txt(ax, 10.87, 6.22, "容器化加载 / OTA 升级 / 算力查询", size=8.2, color=MUTED)
    txt(ax, 10.87, 5.92, "T/BAX 0006.3-2025 第5章", size=7.6, color=MUTED)

    box(ax, 8.85, 4.55, 4.05, 0.98, "#FFF7ED", C3, lw=1.5)
    txt(ax, 10.87, 5.25, "④ 中心应用", size=10.2, weight="bold", color=C3)
    txt(ax, 10.87, 4.88, "VMS / 视图库 / 告警联动 / 检索归档", size=8.2, color=INK)

    # 数据流箭头
    # 修复：原在 x=8.62 处放两个竖排标签「事件+抓拍」「算法包」，挤在 0.45 宽的
    # 箭头通道里、贴住两侧框边，可读性差。改为：箭头保持干净，语义由顶部副标题
    # 与底部两个说明框承载（绿色=事件回传、紫色=算法下发已在框内文字写明）。
    arrow(ax, 2.45, 5.90, 2.85, 5.90, color=C1, lw=1.8)   # 采集->边缘
    arrow(ax, 8.40, 5.90, 8.85, 5.90, color=C2, lw=2.0)   # 边缘->中心（事件）
    arrow(ax, 8.85, 6.35, 8.40, 6.35, color=C5, lw=1.4, ls="--")  # 算法下发（反向）

    # 底部两条链路说明
    box(ax, 0.45, 1.05, 6.05, 2.55, "#F0FDF6", C2, lw=1.4)
    txt(ax, 3.47, 3.28, "绿色：结构化元数据回传（省带宽）", size=9.8, weight="bold", color=C2)
    txt(ax, 3.47, 2.90, "32 Mbps 主码流 -> 约 342 kbps 事件流（16 路，省 98.9%）",
        size=8.6, color=INK)
    txt(ax, 3.47, 2.52, "检测率>=95% / 误检率<=10%（GB/T 30147-2013）",
        size=8.4, color=INK)
    txt(ax, 3.47, 2.16, "结果输出<=1 s；轮巡时延须按每路每轮倒推",
        size=8.4, color=INK)
    txt(ax, 3.47, 1.78, "Trait：省的不是算力总量，是带宽与数据出域风险",
        size=8.0, color=MUTED)

    box(ax, 6.80, 1.05, 5.95, 2.55, "#FEF2F2", C4, lw=1.4, ls="--")
    txt(ax, 9.77, 3.28, "红色虚线：原始视频默认不出域", size=9.8, weight="bold", color=C4)
    txt(ax, 9.77, 2.90, "人脸/车牌留本地，只上传脱敏结构化字段", size=8.6, color=INK)
    txt(ax, 9.77, 2.52, "799号令：视频留存>=30日；事件存储不替代录像义务",
        size=8.4, color=INK)
    txt(ax, 9.77, 2.16, "人脸办法：本地存储、10万人备案、PIA>=3年",
        size=8.4, color=INK)
    txt(ax, 9.77, 1.78, "视频按需调取子码流，元数据常传 + 视频按需",
        size=8.0, color=MUTED)

    footer(ax, "依据 GB/T 30147-2013、T/BAX 0006.3-2025、GB/T 28181-2022、GA/T 1400、国务院令799号绘制（示意图）")
    save(fig, "arch-system.png")


# ============================================================
# 图2：算力—带宽—时延三角（三约束框出可交付路数）
# ============================================================
def fig_triangle():
    fig, ax = newfig()
    header(ax, "图2  算力、带宽与时延的三角约束",
           "三者共同框出每台边缘盒「可交付路数」，任一项被忽略都会在验收时暴露")

    # 三角三个顶点框
    # 修复：原带宽/时延顶点框 cy=3.20（下沿 2.48），与底部说明框（顶 2.90）重叠
    # 压字。把两个下顶点框上移到 cy=3.55（下沿 2.83），底部说明框顶 2.90 仍会压
    # 0.07——因此再把底部说明框高度从 1.85 收到 1.72（顶变 2.77），留出 0.06 间隙；
    # 同时把两个下顶点框的宽收窄到 3.0、外移，避免与底部框左右边缘挤在一起。
    tri = [
        (6.60, 6.55, "算力", "有效算力 C_eff=eta*Ctops\n16 TOPS x 0.5 = 8 TOPS", C3, "#FFF7ED"),
        (1.75, 3.62, "带宽", "回传 B ≈ 342 kbps\n主码流 32 Mbps -> 省 98.9%", C2, "#F0FDF6"),
        (11.45, 3.62, "时延", "单帧 64 ms / 轮巡 1.02 s\nGB/T 30147 输出<=1 s", C4, "#FEF2F2"),
    ]
    for cx, cy, name, desc, col, fc in tri:
        bw = 3.10
        box(ax, cx - bw / 2, cy - 0.66, bw, 1.32, fc, col, lw=1.6)
        txt(ax, cx, cy + 0.32, name, size=11.0, weight="bold", color=col)
        for j, line in enumerate(desc.split("\n")):
            txt(ax, cx, cy + 0.0 - j * 0.34, line, size=8.2, color=INK)

    # 三角连线（虚线，双向语义）——端点随顶点框上移调整
    arrow(ax, 5.15, 5.85, 3.05, 4.32, color=CGREY, lw=1.3, ls="--")
    arrow(ax, 8.05, 5.85, 10.15, 4.32, color=CGREY, lw=1.3, ls="--")
    arrow(ax, 3.32, 3.62, 9.88, 3.62, color=CGREY, lw=1.3, ls="--")

    # 中心结论框
    box(ax, 4.35, 4.55, 4.50, 0.90, "#EFF6FF", C1, lw=1.8)
    txt(ax, 6.60, 5.12, "可交付路数 = min(算力上限, 带宽上限, 时延上限)",
        size=9.8, weight="bold", color=C1)
    txt(ax, 6.60, 4.79, "算例1：16 TOPS 单算法满帧仅 8 路；3 算法仅 2.7 路",
        size=8.4, color=INK)

    # 底部左：有效算力换算条（高度收到 1.72，顶 2.77，避开上移后的带宽框）
    box(ax, 0.55, 1.05, 5.95, 1.72, "#F5F3FF", C5, lw=1.4)
    txt(ax, 3.52, 2.48, "算力口径换算（算例 1 / 10）", size=9.8, weight="bold", color=C5)
    txt(ax, 3.52, 2.12, "N = eta*Ctops*10^12 / (2*Mmac*f*k)", size=9.0, color=INK)
    txt(ax, 3.52, 1.78, "Mmac=20 G/帧, f=25, k=1, eta=0.5 -> N=8 路",
        size=8.4, color=INK)
    txt(ax, 3.52, 1.44, "批处理提利用率但增时延；视频结构化优先保时延",
        size=8.0, color=MUTED)

    # 底部右：三个算例数字卡
    box(ax, 6.80, 1.05, 5.95, 1.72, "#FFF7ED", C3, lw=1.4)
    txt(ax, 9.77, 2.48, "三笔账的量级（算例 2 / 3 / 4）", size=9.8, weight="bold", color=C3)
    txt(ax, 9.77, 2.12, "1000 路：中心 2 Gbps vs 边缘 21.6 Mbps（差 92 倍）",
        size=8.4, color=INK)
    txt(ax, 9.77, 1.78, "但两边算力总量都约 2000 TOPS（省的不是算力）",
        size=8.4, color=INK)
    txt(ax, 9.77, 1.44, "壳温 Delta T=P/(hA)=20/(8*0.12)=20.8 K（算例 8）",
        size=8.0, color=MUTED)

    footer(ax, "依据工程基准/演示估算绘制；TOPS 须注明 INT8/INT4/FP16 精度口径（示意图，须以实测为准）")
    save(fig, "compute-bandwidth.png")


# ============================================================
# 图3：六类场景共用骨架
# ============================================================
def fig_scene():
    fig, ax = newfig()
    header(ax, "图3  六类典型应用场景",
           "共用「利旧接入 -> 本地推理 -> 事件回传 -> 平台联动」骨架，算法组合与算力档各异")

    spine = ["利旧接入", "本地推理", "事件回传", "平台联动"]
    n = len(spine)
    gap = 0.22
    sw = 2.65
    total = n * sw + (n - 1) * gap
    startx = (W - total) / 2
    sy = 4.95
    for i, s in enumerate(spine):
        x = startx + i * (sw + gap)
        col = C2 if s == "事件回传" else (C5 if s == "平台联动" else C1)
        fc = "#F0FDF6" if s == "事件回传" else "#EFF6FF"
        box(ax, x, sy, sw, 0.80, fc, col, lw=1.4)
        txt(ax, x + sw / 2, sy + 0.40, s, size=10.0, weight="bold", color=col)
        if i < n - 1:
            arrow(ax, x + sw + 0.02, sy + 0.40, x + sw + gap - 0.02, sy + 0.40,
                  color=CGREY, lw=1.4)

    top = [
        ("明厨亮灶", "带宽受限门店", "烟火/离岗，6 TOPS", C1, "#EFF6FF"),
        ("智慧工地", "22 TOPS 门槛", "安全帽/扬尘/入侵", C3, "#FFF7ED"),
        ("老旧小区", "存量摄像机", "人脸/车辆/异常", C5, "#F5F3FF"),
    ]
    bw, bh = 3.85, 1.05
    xs = [0.55, 4.68, 8.81]
    for (name, pain, sol, col, fc), x in zip(top, xs):
        box(ax, x, 6.30, bw, bh, fc, col, lw=1.4)
        txt(ax, x + bw / 2, 6.99, name, size=9.8, weight="bold", color=col)
        txt(ax, x + bw / 2, 6.70, pain, size=8.2, color=MUTED)
        txt(ax, x + bw / 2, 6.47, sol, size=8.2, color=INK)
        arrow(ax, x + bw / 2, 6.28, x + bw / 2, sy + 0.82, color=CGREY, lw=1.0)

    bot = [
        ("园区周界", "数据不出域", "周界入侵/烟火", C4, "#FEF2F2"),
        ("工业厂区", "危险区闯入", "多算法+双电源", C2, "#F0FDF6"),
        ("交通卡口", "流量统计", "车牌/违章，误差±15%", C1, "#EFF6FF"),
    ]
    for (name, pain, sol, col, fc), x in zip(bot, xs):
        box(ax, x, 2.60, bw, bh, fc, col, lw=1.4)
        txt(ax, x + bw / 2, 3.29, name, size=9.8, weight="bold", color=col)
        txt(ax, x + bw / 2, 3.00, pain, size=8.2, color=MUTED)
        txt(ax, x + bw / 2, 2.77, sol, size=8.2, color=INK)
        arrow(ax, x + bw / 2, 3.67, x + bw / 2, sy + 0.02, color=CGREY, lw=1.0)

    txt(ax, W / 2, 1.85,
        "核心：先按带宽定回传策略，再按算力定路数与算法数，最后合规决定数据去留",
        size=9.4, color=C4, weight="bold")
    footer(ax, "依据工商标注、T/BAX 0006.3-2025、GB/T 30147-2013、国务院令799号绘制（示意图；厂商口径未独立复现）")
    save(fig, "scene-topology.png")


if __name__ == "__main__":
    fig_arch()
    fig_triangle()
    fig_scene()
    print("all figures done")
