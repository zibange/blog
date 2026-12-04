# -*- coding: utf-8 -*-
"""环境传感器终端产品综述 —— 封面图（程序化生成，无 AI 位图/无水印）

构图：深蓝渐变背景 + 数据中心冷通道机柜（进风侧温湿度探头光点）
      + 吊顶下的 CO2/PM2.5/甲醛多参数探头 + 地板下水浸绳
      + 各探头经 RS-485 绿色数据光带汇聚到动环网关
      + 网关经一条蓝色光带连向云端监控平台（热力图/告警）。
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
    """画一个探头/数据节点光点：外圈柔光 + 内芯亮点。"""
    for rr, a in [(r * 2.2, 30), (r * 1.4, 70), (r, 210)]:
        draw.ellipse([cx - rr, cy - rr, cx + rr, cy + rr],
                     fill=(color[0], color[1], color[2], a))


def draw_scene(img):
    """在底图上画机柜列、探头、水浸绳、汇聚光带与云端平台。"""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    ground_y = 850

    # --- 左中部：冷通道机柜列（4 面机柜，透视剪影）---
    racks = []
    for i in range(4):
        rx = 150 + i * 150
        ry = 560 + i * 12
        rw, rh = 120, 270
        racks.append((rx, ry))
        # 机柜体
        d.rectangle([rx, ry, rx + rw, ry + rh],
                    fill=(16, 42, 72, 250), outline=(95, 150, 205, 220), width=3)
        # 机柜内设备横条（服务器 U 位）
        for u in range(8):
            uy = ry + 22 + u * 28
            d.line([(rx + 12, uy), (rx + rw - 12, uy)],
                   fill=(55, 95, 140, 160), width=3)
            # 设备指示灯点
            d.ellipse([rx + rw - 26, uy - 3, rx + rw - 20, uy + 3],
                      fill=(80, 220, 170, 200))
        # 机柜进风侧温湿度探头（前门内侧）
        px, py = rx + 18, ry + 46
        d.rectangle([px - 9, py - 12, px + 9, py + 12],
                    fill=(30, 70, 110, 245), outline=(110, 200, 240, 230), width=2)
        node(d, px, py, 5, (120, 225, 245, 255))

    # --- 顶部：吊顶多参数探头（CO2 / PM2.5 / 甲醛）---
    ceiling_probes = [(300, 430), (620, 400), (940, 430)]
    for i, (cx, cy) in enumerate(ceiling_probes):
        d.line([(cx, 300), (cx, cy)], fill=(120, 165, 210, 200), width=3)  # 吊杆
        d.ellipse([cx - 22, cy - 16, cx + 22, cy + 16],
                  fill=(26, 58, 92, 250), outline=(110, 200, 240, 230), width=2)
        node(d, cx, cy, 6, (150, 230, 200, 255))

    # --- 地板下：水浸感应绳（沿地面的折线 + 检测点）---
    rope_pts = [(120, 865), (400, 872), (700, 860), (1000, 870)]
    glow_line(d, rope_pts, (110, 180, 240, 180), width=4, glow=12)
    for rx, ry in rope_pts:
        node(d, rx, ry, 4, (120, 200, 255, 255))

    # --- 汇聚：各探头 -> 动环网关（中部机柜旁的网关主机）---
    gx, gy = 980, 660
    d.rectangle([gx - 60, gy, gx + 60, ground_y - 10],
                fill=(14, 38, 68, 252), outline=(130, 185, 235, 230), width=3)
    for i in range(3):
        for j in range(2):
            px = gx - 38 + i * 34
            py = gy + 34 + j * 46
            d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=(80, 225, 175, 230))
    # 网关汇聚天线
    d.line([(gx, gy), (gx, gy - 90)], fill=(150, 200, 240, 255), width=5)
    node(d, gx, gy - 90, 9, (120, 240, 195, 255))

    gw_ant = (gx, gy - 90)
    # 机柜探头 -> 网关 的绿色数据光带
    for rx, ry in racks:
        px, py = rx + 18, ry + 46
        mx = (px + gx) // 2
        my = min(py, gy) - 40
        glow_line(d, [(px, py), (mx, my), gw_ant], (110, 235, 185, 170), width=3, glow=12)
    # 吊顶探头 -> 网关 的数据光带
    for cx, cy in ceiling_probes:
        mx = (cx + gx) // 2
        my = min(cy, gy) - 30
        glow_line(d, [(cx, cy), (mx, my), gw_ant], (110, 235, 185, 150), width=2, glow=10)

    # --- 右侧：云端监控平台（云朵 + 回传光带 + 热力图色块）---
    cloud_cx, cloud_cy = 1300, 430
    glow_line(d, [gw_ant, (1130, 520), (cloud_cx - 70, cloud_cy + 40)],
              (120, 180, 245, 220), width=6, glow=24)
    for (ox, oy, ow, oh) in [(-95, 10, 125, 70), (-35, -32, 135, 92),
                             (48, -10, 125, 75), (-75, 42, 180, 58)]:
        d.ellipse([cloud_cx + ox, cloud_cy + oy - oh // 2,
                   cloud_cx + ox + ow, cloud_cy + oy + oh // 2],
                  fill=(30, 70, 115, 235), outline=(120, 175, 230, 200), width=2)
    # 云上热力图 small grid（暖冷色块）
    for r in range(2):
        for c in range(4):
            bx = cloud_cx - 60 + c * 32
            by = cloud_cy + r * 26 - 14
            heat = [(235, 130, 80), (230, 170, 90), (110, 200, 180), (90, 160, 220)][(c + r) % 4]
            d.rectangle([bx, by, bx + 26, by + 20], fill=heat + (200,))

    # 轻微辉光模糊叠回底图
    layer = layer.filter(ImageFilter.GaussianBlur(0.5))
    img = Image.alpha_composite(img.convert("RGBA"), layer)
    return img.convert("RGB")


def add_title(img):
    """叠加标题：深色半透明圆角底衬 + 白字。"""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle([120, 96, W - 120, 300], radius=26,
                        fill=(6, 18, 36, 205), outline=(120, 165, 215, 160), width=2)
    f1 = font(68, bold=True)
    f2 = font(30, bold=False)
    main = "环境传感器终端"
    sub = "温湿度 · CO2 · PM2.5 · 甲醛 · 水浸 —— 测准、布对点、常年在线的环境数据入口"
    d.text((W // 2, 168), main, font=f1, fill=(255, 255, 255, 255), anchor="mm")
    d.text((W // 2, 252), sub, font=f2, fill=(175, 210, 245, 255), anchor="mm")
    f3 = font(28, bold=False)
    d.text((W - 150, H - 60), "product overview", font=f3,
           fill=(150, 185, 220, 180), anchor="mm")
    return Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")


if __name__ == "__main__":
    img = gradient_bg()
    img = draw_scene(img)
    img = add_title(img)
    path = os.path.join(OUT, "cover.png")
    img.save(path, "PNG")
    # 留一份 cover_raw（无标题底图）便于复核
    raw_img = gradient_bg()
    raw_img = draw_scene(raw_img)
    raw_img.save(os.path.join(OUT, "cover_raw.png"), "PNG")
    print("cover saved:", path, img.size)
