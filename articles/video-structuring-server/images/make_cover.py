# -*- coding: utf-8 -*-
"""视频结构化分析服务器产品综述 —— 封面图（程序化生成，无 AI 位图/无水印）

构图（1536 x 1024）：
  - 深蓝渐变背景 + 网格底纹（机房/数据空间感）；
  - 左侧数百路视频流汇聚带（实时流 + 离线录像库）；
  - 中部一排机架式解析服务器，内部标注六段解析链与 GB/T 46344.2 指标；
  - 绿色结构化光带把元数据 + 抓拍图 + 特征向量写入右侧视图库；
  - 右侧视图库与三类检索（属性 / 以图搜图 / 事件）卡片；
  - 底部橙红色合规/时限标注条；顶部深色半透明圆角底衬 + 白字标题。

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
    # 淡淡的网格线，暗示数据空间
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
    """绘制主体场景：视频流 -> 解析服务器阵列 -> 视图库与检索。"""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    # ---- 左侧：视频汇聚（实时流 + 离线录像）----
    # 修复：原三个主框底边 870，与底部绿色说明文字（y=875）和橙色标注条（y=900）
    # 挤在一起并压字。将三框底边统一收到 845，说明文字移到 y=862 的独立留白带。
    d.rounded_rectangle([45, 300, 340, 845], radius=14,
                        fill=(20, 48, 82, 225), outline=(120, 170, 210, 180), width=3)
    d.text((70, 322), "视频汇聚接入", font=font(24, True), fill=(215, 235, 250, 255))
    items = [
        ("实时视频流", "GB28181 / 1000 路"),
        ("离线录像库", "MP4 / AVI / 648 TB"),
        ("前端画质", "CIF~4K / GB 50198 四级"),
        ("传输带宽", "2.2 Gbps（含开销）"),
    ]
    for i, (name, sub) in enumerate(items):
        y = 380 + i * 112
        d.rounded_rectangle([70, y, 315, y + 84], radius=8,
                            fill=(32, 66, 104, 240), outline=(120, 200, 245, 220), width=2)
        d.text((88, y + 12), name, font=font(19, True), fill=(180, 225, 250, 255))
        d.text((88, y + 48), sub, font=font(16), fill=(150, 200, 235, 255))
        node(d, 330, y + 42, 7, (120, 200, 245, 255))

    # ---- 中部：机架式解析服务器阵列 ----
    bx0, by0, bx1, by1 = 410, 300, 965, 845
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=18,
                        fill=(16, 42, 74, 235), outline=(110, 225, 170, 235), width=4)
    d.text((bx0 + 28, by0 + 22), "视频结构化分析服务器集群",
           font=font(27, True), fill=(150, 255, 200, 255))
    d.text((bx0 + 28, by0 + 64), "GB/T 46344.1~.5-2025  |  六大类分析能力",
           font=font(17), fill=(180, 230, 205, 255))

    # 三台机架（竖排）——每张机架画出六段流水线
    stages = ["硬解抽帧", "图像增强", "目标检测", "跨帧跟踪", "属性识别", "特征提取"]
    for k, ry in enumerate([400, 545, 690]):
        d.rounded_rectangle([bx0 + 28, ry, bx1 - 28, ry + 122], radius=10,
                            fill=(24, 56, 92, 240), outline=(95, 175, 215, 210), width=2)
        d.text((bx0 + 42, ry + 8), "解析节点 %d" % (k + 1), font=font(16, True),
               fill=(190, 230, 250, 255))
        d.text((bx1 - 220, ry + 8), "0.88 TFLOP/s/路", font=font(14),
               fill=(140, 200, 235, 255))
        # 六段小格：两行三列
        for i, st in enumerate(stages):
            row, col = divmod(i, 3)
            sx = bx0 + 42 + col * 158
            sy = ry + 38 + row * 39
            d.rounded_rectangle([sx, sy, sx + 146, sy + 32], radius=5,
                                fill=(36, 84, 120, 245), outline=(110, 225, 170, 200), width=1)
            d.text((sx + 10, sy + 5), st, font=font(15), fill=(215, 250, 235, 255))
        # 右侧指示灯
        for led in range(3):
            d.ellipse([bx1 - 60, ry + 55 + led * 20, bx1 - 48, ry + 67 + led * 20],
                      fill=(110, 245, 175, 255))

    d.text((bx0 + 28, 808), "单卡有效 70 TOPS -> 79.5 路  |  2000 万目标/天",
           font=font(16), fill=(150, 215, 195, 255))

    # ---- 右侧：视图库与三类检索 ----
    d.rounded_rectangle([1030, 300, 1490, 845], radius=14,
                        fill=(38, 30, 74, 230), outline=(180, 150, 240, 210), width=3)
    d.text((1055, 322), "视图库与检索服务", font=font(24, True), fill=(225, 210, 255, 255))
    cards = [
        ("结构化元数据", "人 / 车 / 物 / 事件对象"),
        ("抓拍图 + 特征向量", "128 维 / ANN 索引"),
        ("属性检索", "10^6 内精确 <=1 s"),
        ("以图搜图", "10^5 内 <=5 s / mAP@20 >=70%"),
        ("事件检索", "绊线 / 徘徊 / 逆行 / 遗留"),
    ]
    for i, (name, sub) in enumerate(cards):
        y = 380 + i * 92
        d.rounded_rectangle([1055, y, 1465, y + 76], radius=8,
                            fill=(55, 42, 100, 235), outline=(180, 150, 240, 200), width=2)
        d.text((1072, y + 10), name, font=font(18, True), fill=(230, 215, 255, 255))
        d.text((1072, y + 44), sub, font=font(15), fill=(190, 175, 230, 255))
        node(d, 1042, y + 38, 6, (180, 150, 240, 255))

    # ---- 光带：左 -> 中（视频流，蓝色），中 -> 右（结构化结果，绿色）----
    glow_line(d, [(340, 420), (375, 420), (375, 585), (410, 585)],
              (110, 200, 250, 255), width=5)
    glow_line(d, [(340, 750), (375, 750), (375, 585), (410, 585)],
              (110, 200, 250, 255), width=5)
    glow_line(d, [(965, 585), (998, 585), (998, 590), (1030, 590)],
              (100, 240, 175, 255), width=6)
    d.text((470, 862), "原始视频 -> 结构化元数据 + 抓拍图 + 特征向量",
           font=font(16), fill=(150, 240, 195, 255))

    # ---- 底部标注条（合规与红线，位置避开所有框体）----
    d.rounded_rectangle([45, 900, 1490, 970], radius=10,
                        fill=(70, 28, 20, 225), outline=(235, 130, 80, 220), width=2)
    d.text((70, 918), "误检率 FPR=FP/(FP+TP) <=10% 时检测率 >=90%  |  799 号令视频 >=30 日  |  GB 35114 唯一明文节点",
           font=font(18, True), fill=(255, 215, 185, 255))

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
    d.text((80, 66), "视频结构化分析服务器产品综述",
           font=font(52, True), fill=(255, 255, 255, 255))
    d.text((82, 148), "把海量录像转成人车物的属性与特征向量  |  面向工程端  |  14 个原创工程算例",
           font=font(23), fill=(175, 225, 255, 255))
    d.text((82, 192), "依据 GB/T 46344.1~.5-2025 / GB/T 46362-2025  |  误检率、检索时限与合规边界逐项对账",
           font=font(18), fill=(140, 235, 195, 255))
    return Image.alpha_composite(img, layer)


if __name__ == "__main__":
    base = gradient_bg()
    scene = draw_scene(base)
    final = draw_title(scene).convert("RGB")
    out = os.path.join(OUT, "cover.png")
    final.save(out, "PNG")
    print("saved:", out)
