# -*- coding: utf-8 -*-
"""机房精密空调产品综述 —— 封面图（程序化生成，无 AI 位图/无水印）

构图（1536 x 1024）：
  - 深蓝渐变背景 + 网格底纹（机房/气流空间感）；
  - 左侧机柜列与地板出风口（IT 显热 135.2 kW / 冷通道 18~27°C）；
  - 中部房间级机房精密空调机组：回风过滤 -> 表冷 -> 加湿再热 -> EC 风机 -> 送风五段，
    下方列 SHR、冷风比、AEER、标准回温型与 PUE 关键数字；
  - 右侧动环监控平台：温度/露点/压差/漏水/水阀开度全量接入，N+X 故障轮值；
  - 蓝色冷风经 500 mm 静压箱送入机柜、绿色状态光带回传动环；
  - 底部橙红标注条列出三本现行标准与切换日期；顶部深色半透明圆角底衬 + 白字标题。

Python 教学要点：
  - PIL 的 ImageDraw.rounded_rectangle 画圆角矩形与半透明底衬；
  - 逐行填充实现垂直渐变（O(H) 而非 O(W*H)，效率更高）；
  - Image.alpha_composite 将 RGBA 半透明图层叠回 RGB 底图；
  - font(size, bold) 用字典缓存已加载字体，避免循环里重复读 TTC 文件；
  - 用 zip(items, ys) 把数据列表与纵坐标配对，循环排版更不容易错位。
"""
import os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.dirname(os.path.abspath(__file__))
W, H = 1536, 1024

# 字体缓存：key=(size, bold)，value=ImageFont 对象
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
    for x in range(0, W, 64):
        d.line([(x, 0), (x, H)], fill=(255, 255, 255, 12), width=1)
    for y in range(0, H, 64):
        d.line([(0, y), (W, y)], fill=(255, 255, 255, 12), width=1)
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


def draw_scene(img):
    """绘制主体场景：机柜列 -> 精密空调机组 -> 动环监控平台。"""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    # ---- 左侧：机柜列与 500 mm 静压箱 ----
    d.rounded_rectangle([45, 300, 340, 845], radius=14,
                        fill=(20, 48, 82, 225), outline=(120, 170, 210, 180), width=3)
    d.text((70, 322), "IT 机柜列与冷通道", font=font(24, True), fill=(215, 235, 250, 255))
    items = [
        ("20 面机柜 x 6 kW", "IT 实际用电量 120 kW"),
        ("显热负荷", "135.2 kW / SHR 0.980"),
        ("地板静压箱", "500 mm / 有效截面 7.60 m2"),
        ("环境与正压", "18~27°C / 露点 5.5~15°C"),
    ]
    for i, (name, sub) in enumerate(items):
        y = 380 + i * 108
        d.rounded_rectangle([70, y, 315, y + 86], radius=8,
                            fill=(30, 68, 108, 225), outline=(110, 185, 225, 190), width=2)
        d.text((86, y + 10), name, font=font(18, True), fill=(200, 235, 255, 255))
        d.text((86, y + 46), sub, font=font(15), fill=(155, 205, 235, 255))
    d.text((70, 810), "与走廊 >=5 Pa / 与室外 >=10 Pa", font=font(15), fill=(150, 220, 200, 255))

    # ---- 中部：机房精密空调机组（五段 + 关键数字）----
    d.rounded_rectangle([390, 300, 1000, 845], radius=14,
                        fill=(18, 52, 74, 230), outline=(95, 220, 175, 210), width=3)
    d.text((415, 322), "机房精密空调机组（房间级）", font=font(25, True),
           fill=(200, 255, 225, 255))
    d.text((415, 362), "GB/T 19413-2024  |  高显热比 / 大风量 / 全年不停机",
           font=font(16), fill=(150, 225, 195, 255))

    stages = ["回风过滤", "表冷盘管", "加湿再热", "EC 风机", "送风静压"]
    sx0, sw, gap = 415, 104, 10
    for i, st in enumerate(stages):
        x = sx0 + i * (sw + gap)
        d.rounded_rectangle([x, 405, x + sw, 490], radius=8,
                            fill=(30, 88, 86, 240), outline=(110, 240, 185, 210), width=2)
        d.text((x + 9, 432), st, font=font(16, True), fill=(215, 255, 235, 255))
        if i < len(stages) - 1:
            arrow_x = x + sw + 1
            d.line([(arrow_x, 448), (arrow_x + gap - 2, 448)],
                   fill=(120, 235, 190, 220), width=3)

    metrics = [
        "送风量 36508 m3/h  |  Δt=11°C  |  冷风比 3.70 <=4.0",
        "名义 EER >=3.20  |  全年 AEER >=4.60  |  过滤 >=C4",
        "送风 24°C -> 回风 35°C（标准回温型，能效高 15%~18%）",
    ]
    for i, line in enumerate(metrics):
        d.text((415, 520 + i * 46), line, font=font(17), fill=(200, 240, 225, 255))

    # 结论高亮框：放在 y=700~825，避开下方光带与标注意见
    d.rounded_rectangle([415, 700, 975, 825], radius=10,
                        fill=(45, 38, 20, 225), outline=(240, 175, 90, 215), width=2)
    d.text((435, 716), "逐区冗余与全年电费", font=font(19, True), fill=(255, 225, 175, 255))
    d.text((435, 752), "B 级 N+1：5 台  |  A 级每区 N+X：2 区 x 3 台 = 6 台",
           font=font(16), fill=(235, 245, 220, 255))
    d.text((435, 786), "PUE 1.322（合规机）vs 1.479（旧机）  |  年省约 13.2 万元",
           font=font(16), fill=(255, 210, 165, 255))

    # ---- 右侧：动环监控与冗余 ----
    d.rounded_rectangle([1050, 300, 1490, 845], radius=14,
                        fill=(38, 30, 74, 230), outline=(180, 150, 240, 210), width=3)
    d.text((1075, 322), "动环监控与故障轮值", font=font(24, True),
           fill=(225, 210, 255, 255))
    cards = [
        ("温湿度与露点", "冷通道 / 机柜进风区测点"),
        ("压差与洁净", "5 Pa / 10 Pa / >=C4 过滤"),
        ("水路与水阀", "开度 / 流量 / 漏水感应"),
        ("风机与告警", "风量 / 传感器故障 / 压力"),
        ("N+X 切换", "单机故障自动轮值不掉温"),
    ]
    for i, (name, sub) in enumerate(cards):
        y = 380 + i * 88
        d.rounded_rectangle([1075, y, 1465, y + 72], radius=8,
                            fill=(55, 42, 100, 235), outline=(180, 150, 240, 200), width=2)
        d.text((1092, y + 8), name, font=font(18, True), fill=(230, 215, 255, 255))
        d.text((1092, y + 40), sub, font=font(15), fill=(190, 175, 230, 255))
        node(d, 1062, y + 36, 6, (180, 150, 240, 255))

    # ---- 光带：机组 -> 机柜（蓝色冷风经地板静压箱）；机组 -> 动环（绿色状态）----
    glow_line(d, [(390, 620), (365, 620), (365, 790), (340, 790)],
              (110, 200, 250, 255), width=5)
    glow_line(d, [(1000, 585), (1025, 585), (1025, 590), (1050, 590)],
              (100, 240, 175, 255), width=6)
    d.text((352, 855), "冷风经 500 mm 静压箱送入冷通道  ->  温湿度与露点闭环回控",
           font=font(16), fill=(150, 235, 205, 255))

    # ---- 底部标注条（三本现行标准；与所有框体留 >=30 px 间隙）----
    d.rounded_rectangle([45, 900, 1490, 970], radius=10,
                        fill=(70, 28, 20, 225), outline=(235, 130, 80, 220), width=2)
    d.text((70, 918), "GB/T 19413-2024（2025-05-01 实施） | GB 50174-2017 冷通道 18~27°C / 露点 5.5~15°C | GB 50462-2024",
           font=font(17, True), fill=(255, 215, 185, 255))

    # 示意图标签（右下角，不与底部标注重叠）
    d.rounded_rectangle([1320, 980, 1490, 1014], radius=6,
                        fill=(10, 25, 45, 200))
    d.text((1340, 986), "示意图 · 非实物", font=font(15), fill=(180, 210, 235, 255))

    img = Image.alpha_composite(img.convert("RGBA"), layer)
    return img


def draw_title(img):
    """顶部深色半透明圆角底衬 + 白字标题，保证对比度。"""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle([45, 42, 1490, 248], radius=18,
                        fill=(6, 16, 32, 205), outline=(120, 180, 230, 160), width=2)
    d.text((80, 66), "机房精密空调产品综述",
           font=font(52, True), fill=(255, 255, 255, 255))
    d.text((82, 148), "恒定温湿度与高显热比  |  面向工程端  |  14 个原创工程算例",
           font=font(23), fill=(175, 225, 255, 255))
    d.text((82, 192), "依据 GB/T 19413-2024 / GB 50174-2017 / GB 50462-2024  |  显热、冷风比、静压箱与 N+X 逐项对账",
           font=font(18), fill=(140, 235, 195, 255))
    return Image.alpha_composite(img, layer)


if __name__ == "__main__":
    base = gradient_bg()
    scene = draw_scene(base)
    final = draw_title(scene).convert("RGB")
    out = os.path.join(OUT, "cover.png")
    final.save(out, "PNG")
    print("saved:", out)
