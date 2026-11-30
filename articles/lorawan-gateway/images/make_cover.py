# -*- coding: utf-8 -*-
"""LoRaWAN物联网关产品综述 —— 封面图（程序化生成，无 AI 位图/无水印）

构图：深蓝渐变夜空 + 一片分散终端（水表/烟感/传感器剪影）
      + 屋顶网关主机 + 从各终端汇聚到网关的多条 LoRa 绿色信号弧
      + 网关经一条蓝色回传光带连向云端网络服务器。
封面文字用 PIL 叠加「深色半透明圆角底衬 + 白字」，保证对比度。

Python 教学要点：
  - PIL 的 ImageDraw.rounded_rectangle 画圆角矩形/底衬；
  - 逐行填充实现垂直渐变（O(H) 而非 O(W*H)，更高效）；
  - Image.alpha_composite 把半透明图层叠回底图（RGBA 混合）；
  - ImageFilter.GaussianBlur 做轻微辉光；
  - ImageFont.truetype 加载微软雅黑，找不到时回退默认字体；
  - draw.arc / draw.line 画弧线与折线，用 joint="curve" 平滑折点。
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
    """深蓝垂直渐变：顶部夜空 #08152B -> 底部 #133A60。逐行画横线实现。"""
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    top = (8, 21, 43)
    bot = (19, 58, 96)
    for y in range(H):
        t = y / (H - 1)  # 归一化位置 0~1
        # 线性插值：每个颜色通道按 t 从 top 过渡到 bot
        c = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        d.line([(0, y), (W, y)], fill=c)
    return img


def glow_line(draw, pts, color, width=5, glow=20):
    """带辉光的折线：先画粗的半透明辉光层，再画亮的细线。"""
    draw.line(pts, fill=tuple(int(c * 0.35) for c in color), width=glow, joint="curve")
    draw.line(pts, fill=color, width=width, joint="curve")


def node(draw, cx, cy, r, color=(120, 180, 230, 255)):
    """画一个终端节点光点：外圈柔光 + 内芯亮点。"""
    for rr, a in [(r * 2.2, 30), (r * 1.4, 70), (r, 200)]:
        draw.ellipse([cx - rr, cy - rr, cx + rr, cy + rr],
                     fill=(color[0], color[1], color[2], a))


def draw_scene(img):
    """在底图上画分散终端、屋顶网关主机、汇聚信号弧与云端回传。"""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    # --- 地面基线 ---
    ground_y = 820
    d.line([(0, ground_y), (W, ground_y)], fill=(70, 110, 155, 160), width=2)

    # --- 左侧：分散终端节点（水表/烟感/传感器剪影）---
    terminals = [(150, 700), (250, 760), (110, 790), (330, 690), (420, 775)]
    for i, (cx, cy) in enumerate(terminals):
        # 小立杆 + 底座
        d.line([(cx, cy), (cx, cy + 40)], fill=(90, 130, 175, 220), width=3)
        d.rectangle([cx - 14, cy - 8, cx + 14, cy + 12],
                    fill=(26, 58, 92, 245), outline=(100, 150, 200, 200), width=2)
        node(d, cx, cy - 8, 5)

    # --- 中部：屋顶网关主机（立式机柜 + 天线）---
    gx, gy = 700, 640
    d.rectangle([gx - 70, gy, gx + 70, ground_y],
                fill=(18, 46, 78, 250), outline=(110, 165, 220, 220), width=3)
    # 机柜面板指示点
    for i in range(4):
        for j in range(2):
            px = gx - 45 + i * 30
            py = gy + 40 + j * 45
            d.ellipse([px - 6, py - 6, px + 6, py + 6],
                      fill=(80, 220, 170, 230))
    # 网关天线（竖杆 + 顶部信号点）
    d.line([(gx, gy), (gx, gy - 120)], fill=(150, 195, 235, 255), width=5)
    node(d, gx, gy - 120, 10, (150, 240, 200, 255))
    # 8 路解调弧形波纹（围绕天线顶部）
    for k in range(3):
        d.arc([gx - 40 - k * 22, gy - 160 - k * 22, gx + 40 + k * 22, gy - 80 + k * 22],
              start=200, end=340, fill=(90, 210, 170, 120 - k * 25), width=3)

    # --- 从各终端汇聚到网关天线的 LoRa 绿色信号弧 ---
    gw_ant = (gx, gy - 120)
    for i, (cx, cy) in enumerate(terminals):
        # 用二次曲线近似：三点折线（起点、上拱中点、终点）
        mx = (cx + gw_ant[0]) // 2
        my = min(cy, gw_ant[1]) - 60 - i * 8
        glow_line(d, [(cx, cy - 8), (mx, my), gw_ant],
                  (110, 235, 185, 200), width=3, glow=14)

    # --- 右侧：云端网络服务器（云朵轮廓 + 回传光带）---
    cloud_cx, cloud_cy = 1180, 430
    # 回传光带：网关天线 -> 云
    glow_line(d, [gw_ant, (960, 520), (cloud_cx - 60, cloud_cy + 40)],
              (120, 180, 245, 220), width=6, glow=24)
    # 云朵（多个椭圆叠加）
    for (ox, oy, ow, oh) in [(-90, 10, 120, 70), (-30, -30, 130, 90),
                             (50, -10, 120, 75), (-70, 40, 170, 60)]:
        d.ellipse([cloud_cx + ox, cloud_cy + oy - oh // 2,
                   cloud_cx + ox + ow, cloud_cy + oy + oh // 2],
                  fill=(30, 70, 115, 235), outline=(120, 175, 230, 200), width=2)
    # 云上数据流点
    for k in range(5):
        px = cloud_cx - 70 + k * 36
        node(d, px, cloud_cy, 4, (150, 220, 255, 255))

    # 轻微辉光模糊叠回底图（alpha_composite 需要两张同尺寸 RGBA 图）
    layer = layer.filter(ImageFilter.GaussianBlur(0.5))
    img = Image.alpha_composite(img.convert("RGBA"), layer)
    return img.convert("RGB")


def add_title(img):
    """叠加标题：深色半透明圆角底衬 + 白字。"""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle([120, 96, W - 120, 300], radius=26,
                        fill=(6, 18, 36, 205), outline=(120, 165, 215, 160), width=2)
    f1 = font(70, bold=True)
    f2 = font(32, bold=False)
    main = "LoRaWAN 物联网关"
    sub = "8 路并行解调 · CN470 96 信道 · ADR 自适应速率 —— 把海量低速率节点汇聚回传"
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
