# -*- coding: utf-8 -*-
"""紧急报警柱产品综述 —— 三张矢量示意图

图序严格按正文出现顺序：
  图1 arch-system      系统架构（六层构成 + 双链路上报 + 平台联动 + 值守闭环）（1.4）
  图2 response-budget  端到端响应预算（左，算例1）+ 双链路可用性（右，算例4）（二、算例后）
  图3 scene-topology   六类应用场景共用骨架（五）

配色、坐标系用法沿用成熟模板（见 content-factory §7.3）：
  - newfig() 把整幅画布当成一个 axes（数据坐标 0~W, 0~H），隐藏刻度与轴线；
  - 所有元素（含条形图）都用同一套数据坐标，绝不混用 add_axes 的图幅比例坐标；
  - 全局字体 Microsoft YaHei；戒用 ↔ / ✓ / ≪ / ₂ 等微软雅黑无字形字符。

Python 教学要点：
  - os.path.dirname(os.path.abspath(__file__))：脚本所在目录，图片输出到本目录；
    用 __file__ 而非裸相对路径，保证从任意工作目录运行都能正确落盘。
  - matplotlib.use("Agg")：无界面后端，自动化环境只出 PNG 不开窗口，
    必须在 import pyplot 之前调用。
  - FancyBboxPatch / FancyArrowPatch：画圆角框与带箭头连线。
  - ax.barh / ax.bar 直接在数据坐标画条形图，注意 left 参数指定堆叠起点。
"""
import os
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
C1 = "#1F6FEB"   # 主蓝（感知 / 4G 链路）
C2 = "#0E9F6E"   # 绿（触发 / 有线 / 合规）
C3 = "#E8833A"   # 橙（声光 / 权衡）
C4 = "#C2410C"   # 深橙（红线 / 超标 / 告警）
C5 = "#7C3AED"   # 紫（主控 / 平台）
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
        ha="center", va="center", zorder=6, rotation=0):
    """统一文字样式：显式指定字体族，避免中文丢失。rotation 用于斜线旁标注。"""
    ax.text(x, y, s, fontsize=size, color=color, weight=weight,
            ha=ha, va=va, zorder=zorder, fontfamily="Microsoft YaHei",
            rotation=rotation)


def arrow(ax, x1, y1, x2, y2, color=C1, lw=1.5, style="-|>"):
    """带箭头连线。connectionstyle 让连线略带弧度更自然。"""
    p = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style,
                        mutation_scale=13, linewidth=lw, color=color,
                        connectionstyle="arc3,rad=0", zorder=5)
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
    """统一保存：bbox_inches='tight' 会裁掉空白，但这里是满画布，直接 savefig。"""
    path = os.path.join(OUT, name)
    fig.savefig(path, facecolor=BG, dpi=140)
    plt.close(fig)
    print("saved:", path)


# ============================================================
# 图1：系统架构 —— 六层构成 + 双链路上报 + 平台联动 + 值守闭环
# ============================================================
def fig_arch():
    fig, ax = newfig()
    header(ax, "图1  紧急报警柱系统架构",
           "六层构成（触发→感知→主控→声光→通信→供电自检），双链路上报并经平台联动形成值守闭环")

    # 左侧标注：现场人机入口
    box(ax, 0.35, 6.30, 1.55, 1.0, "#F0FDF6", C2, lw=1.6)
    txt(ax, 1.12, 6.92, "现场的人", size=10.0, weight="bold", color=C2)
    txt(ax, 1.12, 6.55, "按下 SOS", size=8.8, color=INK)
    txt(ax, 1.12, 6.35, "4~25 N / 防误触", size=7.6, color=MUTED)

    # 中部六层架构（自上而下堆叠），每层框高 0.78，间距 0.15
    layers = [
        ("① 触发交互层", "SOS 按键 + 防护盖 + 自锁 + 状态指示", C2, "#F0FDF6"),
        ("② 感知采集层", "广角夜视摄像 + 降噪拾音 + 扬声器", C1, "#EFF6FF"),
        ("③ 主控状态机层", "触发判定 + 编码 + 点位 + 本地联动", C5, "#F5F3FF"),
        ("④ 声光警示层", "红蓝爆闪警灯 + 高分贝音柱（震慑）", C3, "#FFF7ED"),
        ("⑤ 通信上报层", "SIP 注册心跳 + 有线/4G 双链路", C1, "#EFF6FF"),
        ("⑥ 供电自检层", "主备电切换 + 太阳能 + 离线/故障告警", C4, "#FEF2F2"),
    ]
    lx, lw = 2.35, 5.05
    ys = [6.30, 5.37, 4.44, 3.51, 2.58, 1.65]
    for (name, desc, ec, fc), y in zip(layers, ys):
        box(ax, lx, y, lw, 0.78, fc, ec, lw=1.5)
        txt(ax, lx + 0.16, y + 0.50, name, size=9.6, weight="bold", color=ec, ha="left")
        txt(ax, lx + 0.16, y + 0.20, desc, size=8.5, color=INK, ha="left")

    # 层间向下箭头（表示处理流）
    for i in range(len(ys) - 1):
        arrow(ax, lx + lw / 2, ys[i] + 0.02, lx + lw / 2, ys[i + 1] + 0.80,
              color=CGREY, lw=1.0)

    # 现场 → 触发层
    arrow(ax, 1.92, 6.80, lx - 0.05, 6.70, color=C2, lw=1.8)

    # 右侧：双链路 → 平台 → 值守
    # 通信上报层 → 双链路
    box(ax, 7.95, 2.35, 1.85, 1.85, "#F5F3FF", C5, lw=1.6)
    txt(ax, 8.88, 3.92, "双链路", size=10.0, weight="bold", color=C5)
    txt(ax, 8.88, 3.48, "有线 / 4G", size=8.6, color=C2)
    txt(ax, 8.88, 3.10, "互为备份", size=8.6, color=INK)
    txt(ax, 8.88, 2.72, "心跳在线", size=8.6, color=INK)
    arrow(ax, lx + lw, 2.97, 7.90, 3.05, color=C1, lw=1.8)

    # 双链路 → 平台
    box(ax, 10.15, 2.35, 2.55, 1.85, "#EFF6FF", C1, lw=1.6)
    txt(ax, 11.42, 3.92, "监控中心 / 接警平台", size=9.6, weight="bold", color=C1)
    txt(ax, 11.42, 3.48, "弹窗 + 声光提示", size=8.6, color=INK)
    txt(ax, 11.42, 3.10, "准确指示柱号点位", size=8.6, color=INK)
    txt(ax, 11.42, 2.72, "录音录像 ≥90 d", size=8.6, color=MUTED)
    arrow(ax, 9.82, 3.27, 10.12, 3.27, color=C1, lw=1.8)

    # 平台 → 值守人员
    box(ax, 10.15, 4.75, 2.55, 1.35, "#FEF2F2", C4, lw=1.6)
    txt(ax, 11.42, 5.78, "值班员接警", size=9.8, weight="bold", color=C4)
    txt(ax, 11.42, 5.38, "视频核实 + 双向对讲", size=8.6, color=INK)
    txt(ax, 11.42, 5.05, "每月测试（GB/T 29315）", size=8.0, color=MUTED)
    arrow(ax, 11.42, 4.22, 11.42, 4.72, color=C4, lw=1.8)

    # 平台 → 现场对讲/喊话（反馈闭环）
    # 关键：起点取平台框左上角 (10.15,4.05)、终点取主控层右侧 (7.45,5.05)，
    # 两点连线整体位于「双链路」框顶边(y=4.2)之上，避免穿过框压住「有线/4G」文字。
    fb = FancyArrowPatch((10.15, 4.05), (7.45, 5.05), arrowstyle="-|>",
                         mutation_scale=12, linewidth=1.4, color=C3,
                         connectionstyle="arc3,rad=0.12", zorder=4,
                         linestyle="--")
    ax.add_patch(fb)
    txt(ax, 8.80, 4.92, "远程对讲 / 喊话", size=8.4, color=C3, rotation=12)

    # 底部：声光警示与平台同触发
    box(ax, 2.35, 0.90, 5.05, 0.55, "#FFF7ED", C3, lw=1.4)
    txt(ax, 4.88, 1.18, "现场声光震慑：警灯爆闪 + 音柱告警 + 周边引导", size=8.8, color=C3)
    arrow(ax, 4.88, 2.58, 4.88, 1.48, color=C3, lw=1.2)

    footer(ax, "图注：依据 GA/T 1757-2020、GB/T 29315-2022、GB 12663-2019 绘制，为原理示意图，参数以产品检验报告与现场实测为准。")
    save(fig, "arch-system.png")


# ============================================================
# 图2：端到端响应预算（左）+ 双链路可用性（右）
# ============================================================
def fig_response():
    fig, ax = newfig()
    header(ax, "图2  响应预算与链路可用性",
           "左：按下到平台弹窗的端到端时延分解（算例1）；右：双链路带来的可用性跃升（算例4）")

    # ---------- 左：端到端时延堆叠条 ----------
    txt(ax, 3.55, 7.05, "端到端响应 t(e2e) = 0.85 s", size=11.0, weight="bold", color=C1)
    # 水平堆叠条：4 段，总长 0.85 s，按比例映射到 0~8.5 数据单位（1 s = 8 单位）
    scale = 8.0
    segs = [
        ("装置响应 0.40 s", 0.40, C2, "#F0FDF6"),
        ("采集编码 0.10 s", 0.10, C1, "#EFF6FF"),
        ("链路上报 0.15 s", 0.15, C5, "#F5F3FF"),
        ("平台弹窗 0.20 s", 0.20, C3, "#FFF7ED"),
    ]
    ybar, hbar = 5.95, 0.95
    left = 0.95
    for label, val, ec, fc in segs:
        w = val * scale
        ax.barh(ybar, w, left=left, height=hbar, color=fc, edgecolor=ec, lw=1.4, zorder=3)
        # 段内标注：窄段(>=0.75)也写数值，够宽(>=1.4)再补名称；名称同时在下方图例给出
        if w >= 0.75:
            txt(ax, left + w / 2, ybar - 0.20, f"{val:.2f}s", size=7.8, color=INK)
        if w >= 1.4:
            txt(ax, left + w / 2, ybar + 0.22, label.split()[0], size=8.6, color=ec, weight="bold")
        left += w
    # ⚠️ 不要把 2s/3s 画成真实比例的竖线：scale=8 时 x 会到 16.95 > 画布宽 13.2，
    # 线会落在画布外被裁掉。达标对比改为在下方结论框用文字表达。

    # 图例：四段颜色
    lg_x, lg_y = 1.0, 5.0
    for i, (label, val, ec, fc) in enumerate(segs):
        bx = lg_x + i * 1.75
        box(ax, bx, lg_y, 0.30, 0.28, fc, ec, lw=1.2, r=0.05)
        txt(ax, bx + 0.38, lg_y + 0.14, label, size=7.6, color=INK, ha="left")

    # 左侧结论框
    box(ax, 0.95, 3.55, 6.55, 1.15, "#FEF2F2", C4, lw=1.5)
    txt(ax, 1.15, 4.38, "0.85 s 达标，优于 2 s 红线 / 3 s 标称；", size=9.0, color=C4, weight="bold", ha="left")
    txt(ax, 1.15, 4.02, "但 4G 弱信号 + 平台排队会吃掉余量，", size=8.8, color=INK, ha="left")
    txt(ax, 1.15, 3.72, "须按最坏情况实测（算例1/13）。", size=8.8, color=INK, ha="left")

    # ---------- 右：双链路可用性 ----------
    txt(ax, 10.0, 7.05, "双链路可用性跃升", size=11.0, weight="bold", color=C5)
    # 两条横向对比条：可用性用停机小时数反向呈现（越短越好）
    bx, bw = 8.05, 4.25
    txt(ax, 8.05, 6.45, "年停机时长（越短越好）", size=8.8, color=MUTED, ha="left")
    # 单链路 87.6 h
    txt(ax, 8.05, 6.12, "单链路 99%", size=9.0, color=INK, ha="left")
    ax.barh(5.70, bw, left=bx, height=0.42, color="#FEF2F2", edgecolor=C4, lw=1.3, zorder=3)
    txt(ax, bx + bw / 2, 5.70, "87.6 h / 年", size=8.8, color=C4, weight="bold")
    # 双链路 1.75 h（按比例 1.75/87.6*bw ≈ 0.085，画一条极短条并标数值）
    txt(ax, 8.05, 5.28, "双链路 99.98%", size=9.0, color=INK, ha="left")
    short = max(0.35, bw * 1.75 / 87.6)
    ax.barh(4.85, short, left=bx, height=0.42, color="#F0FDF6", edgecolor=C2, lw=1.3, zorder=3)
    txt(ax, bx + short + 0.12, 4.85, "1.75 h / 年", size=8.8, color=C2, weight="bold", ha="left")

    box(ax, 8.05, 3.55, 4.25, 1.05, "#F5F3FF", C5, lw=1.5)
    txt(ax, 8.22, 4.30, "A = 1 - (1-A1)(1-A2)", size=9.2, color=C5, weight="bold", ha="left")
    txt(ax, 8.22, 3.90, "两链路须真正独立；共因失效", size=8.6, color=INK, ha="left")
    txt(ax, 8.22, 3.62, "会让冗余失效（算例4）。", size=8.6, color=INK, ha="left")

    footer(ax, "图注：时延为工程基准估算（装置响应取 GA/T 1757 上限 400 ms）；可用率基于独立性假设，均为演示估算，须现场实测。")
    save(fig, "response-budget.png")


# ============================================================
# 图3：六类应用场景（共用骨架）
# ============================================================
def fig_scene():
    fig, ax = newfig()
    header(ax, "图3  六类典型应用场景",
           "不同场景共用「触发→双链路上报→平台接住→现场威慑→值守闭环」骨架，差异在链路、供电与防护")

    # 顶部：共用骨架横条
    box(ax, 0.6, 6.55, 12.0, 0.62, "#EFF6FF", C1, lw=1.5)
    txt(ax, 6.6, 6.86, "共用骨架：触发 → 双链路上报 → 平台接住 → 现场威慑 → 值守闭环", size=10.0, weight="bold", color=C1)

    # 六个场景卡片：2 行 x 3 列
    cards = [
        ("校园防霸凌", "盲区设柱 + 视频对讲\n联网公安 + 每月测试", C2, "#F0FDF6"),
        ("景区与步道", "太阳能 + 4G/5G 双模\nIP65 + 防雷（算例10/12）", C1, "#EFF6FF"),
        ("城市街道治安", "市政款接公安平台\n联动周边监控广播", C5, "#F5F3FF"),
        ("园区与工厂", "立柱 + 平台\n门禁/视频联动 + 双链路", C3, "#FFF7ED"),
        ("地下停车场", "加强 4G 覆盖\n低位可达按钮（算例4/5）", C4, "#FEF2F2"),
        ("石化矿山", "防爆型 + 隔爆电路\n防爆认证齐全", C4, "#FEF2F2"),
    ]
    cw, ch = 3.85, 2.15
    gx, gy = 0.25, 0.35
    x0, y0 = 0.6, 6.15
    for i, (name, desc, ec, fc) in enumerate(cards):
        row, col = divmod(i, 3)
        x = x0 + col * (cw + gx)
        y = y0 - (row + 1) * (ch + gy)
        box(ax, x, y, cw, ch, fc, ec, lw=1.6)
        txt(ax, x + cw / 2, y + ch - 0.42, name, size=10.4, weight="bold", color=ec)
        ax.plot([x + 0.4, x + cw - 0.4], [y + ch - 0.78, y + ch - 0.78], color=GRID, lw=1.0)
        # 两行描述
        lines = desc.split("\n")
        txt(ax, x + cw / 2, y + 0.95, lines[0], size=8.8, color=INK)
        txt(ax, x + cw / 2, y + 0.55, lines[1], size=8.8, color=INK)

    footer(ax, "图注：依据 GB/T 29315-2022、GA/T 1757-2020 及品类通用做法绘制，为场景示意，具体配置以现场设计与产品检验报告为准。")
    save(fig, "scene-topology.png")


if __name__ == "__main__":
    fig_arch()
    fig_response()
    fig_scene()
    print("all figures done.")
