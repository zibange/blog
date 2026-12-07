# -*- coding: utf-8 -*-
"""入侵报警主机产品综述 —— 封面图（程序化生成，无 AI 位图/无水印）

构图：深蓝渐变背景 + 墙上报警主机面板（两列防区 LED 指示灯）
      + 门磁/红外/紧急按钮/对射四类探测器剪影
      + 探测器信号经绿色光带汇聚到主机
      + 主机经蓝色双链路光带（网络+4G）连向接警中心大屏。
封面文字用 PIL 叠加「深色半透明圆角底衬 + 白字」，保证对比度。

Python 教学要点：
  - PIL 的 ImageDraw.rounded_rectangle 画圆角矩形/底衬；
  - 逐行填充实现垂直渐变（O(H) 而非 O(W*H)，更高效）；
  - Image.alpha_composite 把半透明图层叠回底图（RGBA 混合）；
  - ImageFilter.GaussianBlur 做轻微辉光；
  - ImageFont.truetype 加载微软雅黑，找不到时回退默认字体；
  - draw.arc / draw.line / draw.ellipse 画弧线、折线与光点。
"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = os.path.dirname(os.path.abspath(__file__))
W, H = 1536, 1024


def font(size, bold=False):
    """加载字体：优先微软雅黑（粗体用 msyhbd），失败回退默认。"""
    name = "C:/Windows/Fonts/msyhbd.ttc" if bold else "C:/Windows/Fonts/msyh.ttc"
    try:
        return ImageFont.truetype(name, size)
    except Exception:
        return ImageFont.load_default()


def gradient_bg():
    """深蓝垂直渐变：顶部 #08152B -> 底部 #133A60。逐行画横线实现。"""
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    top = (8, 21, 43)
    bot = (19, 58, 96)
    for y in range(H):
        t = y / (H - 1)  # 归一化位置 0~1
        c = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        d.line([(0, y), (W, y)], fill=c)
    return img


def glow_line(draw, pts, color, width=5, glow=20):
    """带辉光的折线：先画粗的半透明辉光层，再画亮的细线。"""
    draw.line(pts, fill=tuple(int(c * 0.35) for c in color), width=glow, joint="curve")
    draw.line(pts, fill=color, width=width, joint="curve")


def node(draw, cx, cy, r, color=(120, 200, 240, 255)):
    """画一个防区/数据节点光点：外圈柔光 + 内芯亮点。"""
    for rr, a in [(r * 2.2, 30), (r * 1.4, 70), (r, 210)]:
        draw.ellipse([cx - rr, cy - rr, cx + rr, cy + rr],
                     fill=(color[0], color[1], color[2], a))


def draw_scene(img):
    """在底图上画主机面板、四类探测器、汇聚光带与接警中心大屏。"""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    ground_y = 860

    # --- 左中部：墙上的报警主机面板 ---
    px, py, pw, ph = 130, 430, 330, 420
    d.rounded_rectangle([px, py, px + pw, py + ph], radius=18,
                        fill=(16, 42, 72, 250), outline=(110, 175, 230, 235), width=4)
    # 主机顶部标题条
    d.rounded_rectangle([px + 22, py + 22, px + pw - 22, py + 74], radius=8,
                        fill=(26, 62, 100, 255), outline=(95, 150, 205, 200), width=2)
    # 两列防区 LED 指示灯（每列 6 个）
    for col in range(2):
        for row in range(6):
            lx = px + 48 + col * 140
            ly = py + 110 + row * 48
            d.rounded_rectangle([lx, ly, lx + 108, ly + 34], radius=6,
                                fill=(10, 30, 55, 255), outline=(70, 120, 170, 180), width=2)
            # 多数绿灯（正常），两个橙/红灯（报警/防拆）
            led = (80, 225, 175, 240) if not (col == 1 and row in (2, 4)) else (255, 150, 70, 245)
            d.ellipse([lx + 10, ly + 10, lx + 22, ly + 22], fill=led)
            node(d, lx + 16, ly + 16, 4, led)
            for k in range(3):
                d.line([(lx + 34, ly + 12 + k * 6), (lx + 92 - k * 14, ly + 12 + k * 6)],
                       fill=(60, 105, 150, 150), width=2)
    # 主机底部键盘区
    for r in range(2):
        for c in range(4):
            kx = px + 44 + c * 62
            ky = py + ph - 92 + r * 34
            d.rounded_rectangle([kx, ky, kx + 48, ky + 26], radius=5,
                                fill=(30, 68, 108, 240), outline=(100, 160, 215, 190), width=1)

    # --- 左侧：四类探测器剪影 ---
    detectors = [
        (250, 300, "door"),     # 门磁
        (520, 250, "pir"),      # 红外
        (790, 340, "beam"),     # 对射
        (1060, 270, "button"),  # 紧急按钮
    ]
    for cx, cy, kind in detectors:
        if kind == "door":
            d.rectangle([cx - 36, cy - 50, cx - 20, cy + 50], fill=(45, 85, 130, 220), outline=(130, 190, 235, 200), width=2)
            d.rectangle([cx + 16, cy - 50, cx + 32, cy + 50], fill=(45, 85, 130, 220), outline=(130, 190, 235, 200), width=2)
            node(d, cx - 6, cy, 5, (120, 225, 245, 255))
        elif kind == "pir":
            d.rounded_rectangle([cx - 30, cy - 22, cx + 30, cy + 22], radius=8,
                                fill=(26, 58, 92, 250), outline=(120, 200, 240, 230), width=2)
            d.arc([cx - 40, cy - 32, cx + 40, cy + 32], start=200, end=340, fill=(110, 190, 235, 180), width=3)
            node(d, cx, cy, 5, (150, 230, 200, 255))
        elif kind == "beam":
            d.rectangle([cx - 46, cy - 16, cx - 34, cy + 16], fill=(30, 65, 105, 240), outline=(130, 190, 235, 210), width=2)
            d.rectangle([cx + 34, cy - 16, cx + 46, cy + 16], fill=(30, 65, 105, 240), outline=(130, 190, 235, 210), width=2)
            glow_line(d, [(cx - 34, cy), (cx + 34, cy)], (120, 220, 200, 180), width=3, glow=8)
        else:  # button
            d.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=(120, 35, 35, 245), outline=(255, 150, 110, 235), width=3)
            node(d, cx, cy, 8, (255, 180, 120, 255))

    # --- 探测器 -> 主机 的绿色信号汇聚光带 ---
    host_ant = (px + pw, py + 90)
    for cx, cy, _ in detectors:
        glow_line(d, [(cx, cy + 30), (cx, cy + 90), (host_ant[0] + 40, host_ant[1]), host_ant],
                  (110, 210, 170, 170), width=3, glow=10)
    node(d, *host_ant, 9, (130, 240, 195, 255))

    # --- 右上：接警中心大屏 ---
    sx, sy, sw, sh = 1080, 470, 370, 300
    d.rounded_rectangle([sx, sy, sx + sw, sy + sh], radius=14,
                        fill=(12, 34, 62, 250), outline=(120, 180, 230, 230), width=4)
    d.rounded_rectangle([sx + 20, sy + 20, sx + sw - 20, sy + 66], radius=6,
                        fill=(24, 60, 96, 255), outline=(90, 145, 200, 190), width=2)
    # 屏幕内警情条目（防区地址 + 时间）
    for i in range(4):
        ry = sy + 92 + i * 48
        d.rounded_rectangle([sx + 24, ry, sx + sw - 24, ry + 36], radius=5,
                            fill=(18, 48, 80, 250), outline=(70, 120, 170, 170), width=1)
        led = (255, 150, 70, 245) if i == 1 else (80, 225, 175, 230)
        d.ellipse([sx + 36, ry + 12, sx + 48, ry + 24], fill=led)
        node(d, sx + 42, ry + 18, 4, led)
        for k in range(3):
            d.line([(sx + 62, ry + 12 + k * 7), (sx + sw - 60 - k * 30, ry + 12 + k * 7)],
                   fill=(70, 125, 175, 160), width=2)

    # --- 主机 -> 接警中心 的蓝色双链路光带（网络 + 4G）---
    link_start = (px + pw, py + 300)
    glow_line(d, [link_start, (760, 700), (sx, 660)], (95, 175, 240, 200), width=6, glow=22)
    glow_line(d, [link_start, (820, 760), (sx, 720)], (140, 200, 250, 170), width=4, glow=16)
    node(d, sx, 660, 8, (130, 205, 250, 255))
    node(d, sx, 720, 7, (150, 215, 250, 220))

    # --- 地面网格线（科技感）---
    for i in range(9):
        gx = 120 + i * 170
        d.line([(gx, ground_y - 20), (W // 2 + (gx - W // 2) * 2.2, H)],
               fill=(40, 90, 140, 90), width=2)

    # 轻微辉光后叠回底图
    layer = layer.filter(ImageFilter.GaussianBlur(0.4))
    return Image.alpha_composite(img.convert("RGBA"), layer)


def add_title(img):
    """叠加标题与副标题：深色半透明圆角底衬 + 白字，保证对比度。"""
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    # 主标题底衬
    d.rounded_rectangle([150, 74, W - 150, 200], radius=22,
                        fill=(6, 18, 38, 205), outline=(120, 180, 230, 160), width=2)
    d.text((W // 2, 108), "入侵报警主机", font=font(66, bold=True),
           fill=(255, 255, 255, 255), anchor="mm")
    d.text((W // 2, 168), "防区接入 · 布撤防状态机 · 防拆故障监督 · 远程上报",
           font=font(25), fill=(175, 215, 245, 255), anchor="mm")
    # 底部一句话定位
    d.rounded_rectangle([170, H - 130, W - 170, H - 48], radius=16,
                        fill=(6, 18, 38, 195), outline=(120, 180, 230, 140), width=2)
    d.text((W // 2, H - 88), "不漏报 · 误报可控 · 断线断电都能报 · 事件可追溯",
           font=font(24), fill=(220, 240, 255, 255), anchor="mm")
    return Image.alpha_composite(img, overlay)


if __name__ == "__main__":
    img = gradient_bg()
    img = draw_scene(img)
    img = add_title(img)
    path = os.path.join(OUT, "cover.png")
    img.convert("RGB").save(path, "PNG")
    print("cover saved to:", path)
