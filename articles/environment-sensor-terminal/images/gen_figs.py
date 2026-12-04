# -*- coding: utf-8 -*-
"""环境传感器终端产品综述 —— 三张矢量示意图

图序严格按正文出现顺序：
  图1 arch-system      系统架构（敏感元件→调理标定→主控→通信→平台）+ 三种接入形态（1.4）
  图2 sensor-accuracy  CO2 零点漂移累积（左）+ PM2.5 湿度虚高曲线（右）（算例 3/4/6）
  图3 scene-topology   六类应用场景共用骨架（五）

配色、坐标系用法沿用成熟模板（见 content-factory §7.3）：
  - newfig() 把整幅画布当成一个 axes（数据坐标 0~W, 0~H）；
  - footer() 单独开一个 add_axes（用图幅比例），不与绘图区混用 tight 裁剪；
  - 嵌入式曲线图用 fig.add_axes([left,bottom,width,height])（图幅比例定位）；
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
import numpy as np
import matplotlib
matplotlib.use("Agg")  # 必须在 import pyplot 之前设置后端
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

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
C1 = "#1F6FEB"   # 主蓝（感知 / 网络型）
C2 = "#0E9F6E"   # 绿（合格 / 精度充足 / 总线型）
C3 = "#E8833A"   # 橙（漂移 / 湿度 / 权衡）
C4 = "#C2410C"   # 深橙（红线 / 超标 / 告警）
C5 = "#7C3AED"   # 紫（标定 / 平台）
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
        txt(ax, W / 2, H - 1.00, sub, size=8.4, color=MUTED, ha="center")


def footer(ax, s):
    """底部说明条：单独开一个 axes（图幅比例），避免与绘图区坐标系混用。"""
    ax2 = ax.figure.add_axes([0.055, 0.018, 0.89, 0.052], zorder=1)
    ax2.set_xlim(0, 1)
    ax2.set_ylim(0, 1)
    ax2.axis("off")
    p = FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0,rounding_size=0.16",
                       linewidth=1.0, edgecolor=GRID, facecolor="#F6F8FA", zorder=1)
    ax2.add_patch(p)
    ax2.text(0.5, 0.5, s, fontsize=7.1, color=MUTED, ha="center", va="center",
             fontfamily="Microsoft YaHei", zorder=3)


def arrow(ax, x1, y1, x2, y2, color=MUTED, lw=1.5, ls="-", ms="-|>", zorder=4):
    """带箭头连线：ms 是 arrowstyle，mutation_scale 控制箭头大小。"""
    a = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=ms, mutation_scale=11,
                        linewidth=lw, color=color, linestyle=ls,
                        connectionstyle="arc3,rad=0.0", zorder=zorder,
                        shrinkA=0, shrinkB=0)
    ax.add_patch(a)
    return a


def style_axis(a):
    """统一嵌入式曲线图的网格与刻度样式（浅底深字）。"""
    a.set_facecolor("#FFFFFF")
    a.grid(True, color=GRID, lw=0.8, alpha=0.9, zorder=0)
    for sp in a.spines.values():
        sp.set_color(GRID)
    a.tick_params(axis="both", labelsize=8.0, colors=MUTED)


# ============================================================
# 图 1：系统架构 + 三种接入形态
# ============================================================
def fig1():
    fig, ax = newfig()
    title(ax, "图 1  环境传感器终端系统架构 + 三种接入形态",
          "敏感元件经调理标定与主控，以总线/网络/无线三种方式接入监控平台；下方对比三种接入形态的工程取舍")

    # --- 上半部：主通道（自左向右五个节点）---
    # 节点框顶边 = ny + 1.15 = 7.10，低于副标题(y=7.6)留出 0.50 间距
    ny = 5.95
    nodes = [
        (0.45, 2.05, "敏感元件", "温湿度/CO2/PM2.5\n甲醛/水浸", C1, "#EFF6FF"),
        (2.95, 2.05, "调理与标定", "放大滤波·ADC\n标定曲线·补偿", C5, "#F5F3FF"),
        (5.45, 2.05, "主控与存储", "MCU·滑动滤波\n阈值·断网缓存", C5, "#F5F3FF"),
        (7.95, 2.05, "通信接入", "RS-485/以太网\nSNMP/无线", C3, "#FFF7ED"),
        (10.45, 2.30, "监控平台", "热力图·分级告警\n新风/空调联动", C2, "#ECFDF5"),
    ]
    for x, w, name, desc, c, fill in nodes:
        box(ax, x, ny, w, 1.15, fill, c, lw=1.8)
        txt(ax, x + w / 2, ny + 0.78, name, size=10.0, weight="bold", color=c)
        txt(ax, x + w / 2, ny + 0.32, desc, size=7.6, color=INK)
    # 节点间箭头
    for x1, x2 in [(2.50, 2.95), (5.00, 5.45), (7.50, 7.95), (10.00, 10.45)]:
        arrow(ax, x1, ny + 0.58, x2, ny + 0.58, color=C5, lw=1.6)

    # --- 下半部：三种接入形态（三列）---
    base = 3.15
    txt(ax, W / 2, base + 2.35, "三种接入形态", size=11.0, weight="bold", color=INK)
    forms = [
        (0.55, "总线型 RS-485", ["手拉手挂一条总线", "单段 32 节点、要算轮询", "省钱；断一线影响一段"], C2, "#ECFDF5"),
        (4.85, "网络型 SNMP/MQTT", ["每点独立 IP 直连网管", "等保机房 SNMP 强制 v3", "易接入；占交换机口"], C1, "#EFF6FF"),
        (9.15, "无线型 LoRa/NB-IoT", ["电池供电、免布线", "低频上报、受空中时间约束", "灵活；回报频次低"], C5, "#F5F3FF"),
    ]
    for x, name, items, c, fill in forms:
        box(ax, x, base, 3.55, 2.05, fill, c, lw=1.8)
        txt(ax, x + 1.78, base + 1.68, name, size=10.0, weight="bold", color=c)
        for i, it in enumerate(items):
            txt(ax, x + 0.22, base + 1.18 - i * 0.42, it, size=8.2, color=INK, ha="left")

    footer(ax, "注：温湿度元件须远离处理器与电源自热；机房布点按 GB 50174 测服务器进风侧、避开空调直吹（算例 7/10）。")
    fig.savefig(os.path.join(OUT, "arch-system.png"), dpi=140, facecolor=BG)
    plt.close(fig)


# ============================================================
# 图 2：CO2 零点漂移累积（左）+ PM2.5 湿度虚高曲线（右）
# ============================================================
def fig2():
    fig, ax = newfig()
    title(ax, "图 2  精度预算：CO2 零点漂移 + PM2.5 湿度虚高",
          "左：漂移随时间累积，半年可吃掉 ±50 ppm 精度预算（算例 4）；右：高湿吸湿让散射读数虚高（算例 6）")

    lx, lw = 0.55, 6.05
    txt(ax, lx + lw / 2, 6.62, "① CO2 零点漂移累积（算例 4）",
        size=10.0, weight="bold", color=C4)
    # 嵌入式 axes（图幅比例）：底部 3.35、高 2.85，x 轴标签落在 y≈3.1；
    # 下方结论框顶 2.80 与 x 轴标签留 0.30 间隙，避免历史踩过的压字坑。
    a1 = fig.add_axes([lx / W, 3.35 / H, lw / W, 2.85 / H])
    style_axis(a1)
    months = np.arange(0, 13, 1)
    drift_cheap = 10 * months          # 廉价型 10 ppm/月
    drift_good = (20 / 12) * months    # 优质型 20 ppm/年
    a1.plot(months, drift_cheap, color=C4, lw=2.2, marker="o", ms=3.5, zorder=3,
            label="廉价型 10 ppm/月")
    a1.plot(months, drift_good, color=C2, lw=2.2, marker="s", ms=3.5, zorder=3,
            label="优质型 20 ppm/年")
    a1.axhline(50, color=C3, lw=1.6, ls="--", zorder=2)
    a1.text(0.3, 53, "±50 ppm 精度预算", fontsize=8.2, color=C3, weight="bold")
    a1.set_xlim(0, 12)
    a1.set_ylim(0, 135)
    a1.set_xlabel("运行月数", fontsize=8.6, color=INK)
    a1.set_ylabel("零点漂移 (ppm)", fontsize=8.6, color=INK)
    # 图例放右上，避免压住曲线
    a1.legend(loc="upper left", fontsize=7.8, frameon=True, facecolor="#FFFFFF",
              edgecolor=GRID)
    # 结论框（框 1.50~2.80）
    box(ax, lx, 1.50, lw, 1.30, "#FFF1EE", C4, lw=1.8)
    txt(ax, lx + lw / 2, 2.48, "漂移 10 ppm/月 → 半年 60 ppm，超 ±50 ppm 精度",
        size=8.8, weight="bold", color=C4)
    txt(ax, lx + lw / 2, 2.10, "密闭机房禁用 ABC：会把 800 ppm 学成新零点",
        size=7.9, color=INK)
    txt(ax, lx + lw / 2, 1.76, "用参比光路 NDIR + JJG 635 标准气体校准",
        size=7.5, color=MUTED)

    rx, rw = 7.15, 5.45
    txt(ax, rx + rw / 2, 6.62, "② PM2.5 吸湿虚高曲线（算例 6）",
        size=10.0, weight="bold", color=C5)
    a2 = fig.add_axes([rx / W, 3.35 / H, rw / W, 2.85 / H])
    style_axis(a2)
    rh = np.linspace(30, 95, 200)
    gamma = 0.3
    f = (1 - rh / 100) ** (-gamma)
    a2.plot(rh, f, color=C5, lw=2.2, zorder=3)
    a2.axhline(1.0, color=C2, lw=1.5, ls="--", zorder=2)
    a2.axhline(50 / 50, color=C3, lw=1.2, ls=":", zorder=2)
    a2.plot([80], [0.2 ** (-gamma)], "o", color=C4, ms=8, zorder=5)
    a2.annotate("80%RH → 1.6 倍", xy=(80, 0.2 ** (-gamma)), xytext=(48, 2.05),
                fontsize=8.6, color=C4, weight="bold",
                arrowprops=dict(arrowstyle="->", color=C4, lw=1.2))
    a2.set_xlim(30, 95)
    a2.set_ylim(0.8, 2.4)
    a2.set_xlabel("相对湿度 RH (%)", fontsize=8.6, color=INK)
    a2.set_ylabel("读数 / 真值 (倍)", fontsize=8.6, color=INK)
    # 结论框（框 1.50~2.80）
    box(ax, rx, 1.50, rw, 1.30, "#F5F3FF", C5, lw=1.8)
    txt(ax, rx + rw / 2, 2.48, "真实 50 μg/m³ 在 80%RH 读到约 81 μg/m³",
        size=8.5, weight="bold", color=C5)
    txt(ax, rx + rw / 2, 2.10, "从国标限值以下虚高到超标，跨季不可比",
        size=7.8, color=INK)
    txt(ax, rx + rw / 2, 1.76, "选带加热除湿/湿度补偿的散射探头",
        size=7.5, color=MUTED)

    footer(ax, "注：漂移率、吸湿增长因子 γ=0.3 为工程基准/演示估算（算例 4/6）；实际以计量校准与标准方法比对为准。")
    fig.savefig(os.path.join(OUT, "sensor-accuracy.png"), dpi=140, facecolor=BG)
    plt.close(fig)


# ============================================================
# 图 3：六类场景共用骨架
# ============================================================
def fig3():
    fig, ax = newfig()
    title(ax, "图 3  六类典型应用场景",
          "敏感元件经调理标定 → 总线/网络/无线接入 → 监控平台；每类标注重点参数与关键约束")

    # 链路说明行放在副标题(y=7.6)下方 y=7.18；卡片顶边须低于它
    txt(ax, W / 2, 7.18,
        "温湿度/CO2/PM2.5  →  调理标定  →  总线/网络/无线接入  →  平台阈值告警  →  设备联动",
        size=8.8, color=C5, weight="bold")

    # 2 行 × 3 列场景卡片（高 2.20）
    # 第一行 y=4.68 → 顶边 6.88，与说明行留 0.30；
    # 第二行 y=2.08 → 顶边 4.28，与第一行底 4.68 留 0.40 间隔。
    scenes = [
        (0.55, 4.68, "数据中心机房", ["机柜进风侧布点", "温湿度/水浸/露点", "A 级 23±1℃"], C1, "#EFF6FF"),
        (4.85, 4.68, "办公楼宇 IAQ", ["CO2 联动新风", "NDIR 真值非 eCO2", "GB/T 18883 限值"], C2, "#ECFDF5"),
        (9.15, 4.68, "学校/幼儿园", ["CO2/PM2.5/甲醛", "教室活动室布点", "青少年健康优先"], C3, "#FFF7ED"),
        (0.55, 2.08, "医院/实验室", ["压差/细菌总数", "双原理交叉验证", "避开消毒时段"], C4, "#FFF1EE"),
        (4.85, 2.08, "仓储/冷链", ["温湿度全程可溯", "按周期计量校准", "GMP 年检"], C5, "#F5F3FF"),
        (9.15, 2.08, "园区/大棚", ["电池供电免布线", "LoRaWAN 低频上报", "52 号文合规"], C5, "#F5F3FF"),
    ]
    for x, y, name, items, c, fill in scenes:
        box(ax, x, y, 3.55, 2.20, fill, c, lw=1.8)
        txt(ax, x + 1.78, y + 1.82, name, size=10.2, weight="bold", color=c)
        for i, it in enumerate(items):
            txt(ax, x + 0.22, y + 1.30 - i * 0.42, it, size=8.2, color=INK, ha="left")

    footer(ax, "注：参与控制的 CO2 测点必须用 NDIR 真值；eCO2 推算值只做趋势（算例 3/4/11，第 3.2 节）。")
    fig.savefig(os.path.join(OUT, "scene-topology.png"), dpi=140, facecolor=BG)
    plt.close(fig)


if __name__ == "__main__":
    fig1()
    fig2()
    fig3()
    print("3 figures saved to:", OUT)
