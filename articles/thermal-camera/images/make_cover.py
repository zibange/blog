# -*- coding: utf-8 -*-
"""热成像摄像机产品综述 —— 封面图（程序化生成，无 AI 位图 / 无水印）

构图（1536 x 1024）：
  - 深蓝渐变背景 + 网格底纹（夜间无光场景的空间感）；
  - 左侧目标侧：人员/车辆/发热设备、8~14 μm 大气窗口、>=3 K 温差条件、
    普通玻璃遮挡红线，以及一块伪彩热图色块示意；
  - 中部热成像摄像机本体：锗光学与 NUC 快门、非制冷焦平面、NUC/ISP、
    测温反演与双光谱融合、编码联网，底部橙框标出 NETD 与 MRTD 的口径差；
  - 右侧输出侧：点/区域测温、周界联动、GB/T 28181 联网、JJF 1187 校准；
  - 顶部深色半透明圆角底衬 + 白字标题；底部标准条与「示意图·非实物」标注。

Python 教学要点：
  - PIL 的 ImageDraw.rounded_rectangle 画圆角矩形与半透明底衬；
  - 逐行填充实现垂直渐变（O(H) 而非 O(W*H)，效率更高）；
  - Image.alpha_composite 将 RGBA 半透明图层叠回 RGB 底图；
  - font(size, bold) 用字典缓存已加载字体，避免循环里重复读 TTC 文件；
  - zip(items, ys) 把数据列表与纵坐标配对，循环排版更不容易错位；
  - 用 helpers（card / glow_line / node）把重复绘图逻辑封装成函数。
"""
import os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.dirname(os.path.abspath(__file__))
W, H = 1536, 1024

_FONT_CACHE = {}


def font(size, bold=False):
    """加载微软雅黑并用字典缓存；粗体使用 msyhbd.ttc。"""
    key = (size, bold)
    if key not in _FONT_CACHE:
        name = "C:/Windows/Fonts/msyhbd.ttc" if bold else "C:/Windows/Fonts/msyh.ttc"
        try:
            _FONT_CACHE[key] = ImageFont.truetype(name, size)
        except Exception:
            _FONT_CACHE[key] = ImageFont.load_default()
    return _FONT_CACHE[key]


def gradient_bg():
    """深蓝垂直渐变：顶部 #08152B -> 底部 #133A60，逐行画线实现。"""
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    top, bot = (8, 21, 43), (19, 58, 96)
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        d.line([(0, y), (W, y)], fill=c)
    # RGB 底图上不能用带 alpha 的白色（会被当作纯白画成亮网格），改用略亮于底色的深蓝细线
    for x in range(0, W, 64):
        d.line([(x, 0), (x, H)], fill=(28, 60, 96), width=1)
    for y in range(0, H, 64):
        d.line([(0, y), (W, y)], fill=(28, 60, 96), width=1)
    return img


def glow_line(d, pts, color, width=5, glow=18):
    """带辉光的折线：先画粗的半透明光晕，再画亮的细线。"""
    d.line(pts, fill=(color[0], color[1], color[2], 70), width=glow, joint="curve")
    d.line(pts, fill=color, width=width, joint="curve")


def node(d, cx, cy, r, color=(120, 200, 240, 255)):
    """画一个发光数据节点：外圈柔光 + 内芯亮点。"""
    for rr, a in [(r * 2.2, 35), (r * 1.4, 80), (r, 220)]:
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr],
                  fill=(color[0], color[1], color[2], a))


def card(d, x0, y0, x1, y1, title, sub, border, bg=(24, 46, 78, 225),
         ts=17, ss=13, title_col=(220, 238, 252, 255)):
    """封装「圆角卡片 + 标题 + 副标题」，统一边距与配色。"""
    d.rounded_rectangle([x0, y0, x1, y1], radius=8, fill=bg, outline=border, width=2)
    d.text((x0 + 14, y0 + 10), title, font=font(ts, True), fill=title_col)
    d.text((x0 + 14, y0 + 42), sub, font=font(ss), fill=(158, 204, 236, 255))


def draw_heatmap(d, x0, y0, x1, y1):
    """绘制一块伪彩热图色块示意：中部一个高温热源（人物轮廓）加背景渐变。"""
    # 用低分辨率网格填充伪彩色块：蓝(冷) -> 紫 -> 橙 -> 黄(热)
    cols, rows = 36, 8
    cw, ch = (x1 - x0) / cols, (y1 - y0) / rows
    palette = [(24, 40, 96), (60, 36, 140), (140, 42, 128),
               (215, 82, 58), (245, 160, 48), (255, 228, 110)]
    for r in range(rows):
        for c in range(cols):
            # 在 (c=18, r=3~6) 处构造一个人形热斑，其余为冷背景
            hot = max(0.0, 1.0 - ((c - 18) / 3.2) ** 2 - ((r - 4.0) / 2.4) ** 2)
            idx = min(len(palette) - 1, int(hot * (len(palette) - 1)))
            d.rectangle([x0 + c * cw, y0 + r * ch,
                         x0 + (c + 1) * cw + 1, y0 + (r + 1) * ch + 1],
                        fill=palette[idx] + (235,))
    d.rounded_rectangle([x0, y0, x1, y1], radius=6, outline=(150, 195, 230, 210), width=2)
    d.text((x0 + 8, y0 + 4), "伪彩热图示意（热源 = 高温）", font=font(11, True),
           fill=(255, 245, 220, 255))


def draw_scene(img):
    """绘制主体场景：目标辐射 -> 热成像摄像机 -> 输出联动与合规。"""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    # ---- 左侧：目标与无光环境 ----
    d.rounded_rectangle([42, 232, 390, 852], radius=14,
                        fill=(20, 48, 82, 225), outline=(120, 170, 210, 190), width=3)
    d.text((66, 250), "目标与无光环境", font=font(22, True), fill=(215, 235, 250, 255))
    d.text((66, 284), "靠目标自身辐射成像，无需补光", font=font(14), fill=(150, 205, 235, 255))
    left_items = [
        ("人员 / 车辆 / 发热设备", "常温约 300 K · 峰值约 9.66 μm", (110, 185, 225, 190)),
        ("无光 · 轻雾 · 浓烟", "8~14 μm 长波大气窗口", (110, 185, 225, 190)),
        ("目标—背景温差 >=3 K", "GA/T 1708 5.3.9 距离条件", (240, 175, 95, 210)),
        ("普通玻璃遮挡", "长波近似不透，须开锗窗", (240, 120, 100, 230)),
    ]
    for i, (name, sub, col) in enumerate(left_items):
        y = 320 + i * 106
        bg = (72, 30, 30, 220) if i == 3 else ((62, 44, 22, 220) if i == 2 else (30, 68, 108, 225))
        d.rounded_rectangle([66, y, 366, y + 92], radius=8, fill=bg, outline=col, width=2)
        d.text((80, y + 10), name, font=font(16, True),
               fill=(255, 205, 190, 255) if i == 3 else (255, 220, 175, 255) if i == 2 else (200, 235, 255, 255))
        d.text((80, y + 46), sub, font=font(12),
               fill=(255, 175, 160, 255) if i == 3 else (230, 190, 145, 255) if i == 2 else (155, 205, 235, 255))
    # 伪彩热图色块（底 826 < 852，最后卡片底 740，留 6 px 间隙）
    draw_heatmap(d, 66, 746, 366, 826)

    # ---- 中部：热成像摄像机本体 ----
    d.rounded_rectangle([428, 232, 1052, 852], radius=14,
                        fill=(30, 32, 72, 232), outline=(160, 130, 240, 215), width=3)
    d.text((454, 250), "热成像摄像机本体（五层）", font=font(23, True), fill=(225, 215, 255, 255))
    d.text((454, 284), "锗光学 · 非制冷焦平面 · NUC · 测温反演 · 双光谱融合", font=font(14), fill=(180, 165, 235, 255))

    seg_items = [
        ("1  锗光学窗口 + NUC 快门", "F/1.0~1.4 · 窗口加热除霜", (95, 175, 245, 255)),
        ("2  非制冷焦平面 + ROIC", "VOx / a-Si · 160x120~640x480", (180, 140, 245, 255)),
        ("3  NUC / ISP / 伪彩映射", "盲元替代 · 白热黑热伪彩", (180, 140, 245, 255)),
        ("4  测温反演与双光谱配准", "发射率修正 · 目标检测与复核", (240, 175, 95, 255)),
        ("5  编码联网与报警 I/O", "H.265 双码流 · GB/T 28181", (90, 215, 165, 255)),
    ]
    for i, (name, sub, col) in enumerate(seg_items):
        y = 332 + i * 82
        d.rounded_rectangle([454, y, 1026, y + 70], radius=8,
                            fill=(22, 26, 58, 230), outline=col, width=2)
        d.text((470, y + 8), name, font=font(16, True), fill=col)
        d.text((470, y + 38), sub, font=font(13), fill=(185, 200, 225, 255))

    # 中部底部红线口径条（顶 752，与最后一段底 730 留 22 px；底 826 < 852）
    d.rounded_rectangle([454, 752, 1026, 826], radius=8,
                        fill=(62, 42, 20, 225), outline=(245, 160, 80, 220), width=2)
    d.text((470, 762), "NETD <=60 mK  !=  MRTD <=0.8 K（相差约 13 倍）",
           font=font(14, True), fill=(255, 215, 160, 255))
    d.text((470, 792), "发射率设错 0.05：60 °C 目标可虚高到 64.8 °C",
           font=font(12), fill=(255, 185, 155, 255))

    # ---- 右侧：输出、联动与合规 ----
    d.rounded_rectangle([1090, 232, 1494, 852], radius=14,
                        fill=(20, 48, 82, 225), outline=(120, 170, 210, 190), width=3)
    d.text((1114, 250), "输出、联动与合规", font=font(22, True), fill=(215, 235, 250, 255))
    d.text((1114, 284), "测温、告警、证据与校准四账分开算", font=font(14), fill=(150, 205, 235, 255))
    right_items = [
        ("点 / 区域 / 最高温追踪", "±2 °C 或 ±2% 取大者", (240, 175, 95, 220)),
        ("周界与设备联动告警", "越界 + 温差 + 可见光复核", (90, 215, 165, 220)),
        ("视频联网与证据留存", "GB/T 25724 · GB/T 28181", (90, 215, 165, 220)),
        ("标定与检验报告", "JJF 1187 · 168 h 稳定性", (180, 140, 245, 220)),
    ]
    for i, (name, sub, col) in enumerate(right_items):
        y = 320 + i * 126
        d.rounded_rectangle([1114, y, 1470, y + 108], radius=8, fill=(30, 68, 108, 225), outline=col, width=2)
        d.text((1128, y + 12), name, font=font(17, True), fill=(200, 235, 255, 255))
        d.text((1128, y + 50), sub, font=font(13), fill=(155, 205, 235, 255))

    # ---- 连接光带（走三列之间的自由通道，不穿框）----
    glow_line(d, [(390, 440), (428, 440)], (95, 175, 245, 255), width=4, glow=12)
    glow_line(d, [(390, 566), (428, 566)], (95, 175, 245, 255), width=4, glow=12)
    glow_line(d, [(1052, 440), (1090, 440)], (90, 215, 165, 255), width=4, glow=12)
    glow_line(d, [(1052, 566), (1090, 566)], (90, 215, 165, 255), width=4, glow=12)
    # 红色虚线：禁止隔普通玻璃（走顶部通道 y=352，标签缩为「禁玻璃」置于列间隙空白带，
    # 避免首版 (346,322) 压住左侧第一张卡片的右上角）
    d.line([(390, 352), (428, 352)], fill=(240, 120, 100, 255), width=3)
    d.text((394, 300), "禁玻璃", font=font(11, True), fill=(255, 165, 150, 255))
    # 光带节点
    node(d, 409, 440, 5, (150, 220, 255, 255))
    node(d, 1071, 440, 5, (120, 240, 190, 255))
    node(d, 1071, 566, 5, (120, 240, 190, 255))

    img = Image.alpha_composite(img.convert("RGBA"), layer)
    return img


def draw_title_and_footer(img):
    """叠加顶部标题底衬与底部标准条；留出独立留白带避免与主体框压字。"""
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([42, 34, 1494, 178], radius=16,
                        fill=(6, 16, 34, 205), outline=(90, 150, 205, 160), width=2)
    d.text((72, 52), "热成像摄像机产品综述", font=font(46, True), fill=(255, 255, 255, 255))
    d.text((74, 120), "8~14 μm 长波辐射成像 · NETD / MRTD / IFOV · 非接触测温与周界联动 · 面向工程端",
           font=font(19), fill=(175, 220, 250, 255))

    d.rounded_rectangle([42, 878, 1494, 928], radius=10,
                        fill=(8, 22, 42, 200), outline=(80, 135, 185, 150), width=1)
    d.text((66, 890), "依据：GA/T 1708-2020 · GB/T 19870-2018 · DL/T 664-2025 · XF/T 635-2023 · GB/T 38238-2019 · JJF 1187-2008",
           font=font(15), fill=(180, 215, 240, 255))
    d.text((1230, 944), "示意图 · 非实物", font=font(14, True), fill=(150, 185, 215, 255))
    return img


if __name__ == "__main__":
    img = gradient_bg()
    img = draw_scene(img)
    img = draw_title_and_footer(img)
    path = os.path.join(OUT, "cover.png")
    img.convert("RGB").save(path, optimize=True)
    print("saved:", path)
