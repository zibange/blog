# -*- coding: utf-8 -*-
"""火灾自动报警系统产品综述 —— 封面图（程序化生成，无 AI 位图/无水印）

构图：深蓝渐变背景 + 左侧消防控制室（火灾报警控制器与消防联动控制器并排立柜）
      + 面板回路状态灯 + 楼层CRT图形显示大屏
      + 左侧探测器/手报/声光警报器沿楼层展开（绿色信号光带汇聚到主机）
      + 右侧联动模块接通喷淋/防排烟/卷帘/电梯迫降（红色联动光带驱动消防设备）。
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
import math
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
    """画一个数据节点光点：外圈柔光 + 内芯亮点。"""
    for rr, a in [(r * 2.2, 30), (r * 1.4, 70), (r, 210)]:
        draw.ellipse([cx - rr, cy - rr, cx + rr, cy + rr],
                     fill=(color[0], color[1], color[2], a))


def draw_scene(img):
    """在底图上画主体场景：控制室机柜 + CRT大屏 + 楼层探测器 + 联动光带。"""
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    # ---- 地面（透视示意）----
    d.polygon([(0, 930), (W, 930), (W, H), (0, H)], fill=(30, 70, 110, 80))
    for x in range(0, W, 100):
        d.line([(x, 985), (x + 50, 985)], fill=(120, 165, 200, 45), width=4)

    # ---- 左侧楼层剖面 + 探测器（信号入口）----
    for i, fy in enumerate([300, 460, 620]):
        d.line([(40, fy), (350, fy)], fill=(90, 140, 180, 150), width=4)
        # 每层两只探测器（小圆）+ 一只手报（方块）
        for dx in [110, 250]:
            node(d, dx, fy - 26, 7, (110, 230, 160, 255))
        d.rectangle([300, fy - 30, 322, fy - 8], outline=(120, 210, 255, 220), width=3)

    # ---- 中部消防控制室：两台立柜 + CRT大屏 ----
    # 立柜 A（火灾报警控制器）
    d.rounded_rectangle([430, 250, 610, 900], radius=16,
                        fill=(25, 55, 85, 235), outline=(120, 200, 240, 220), width=4)
    # 立柜 B（消防联动控制器）
    d.rounded_rectangle([630, 250, 810, 900], radius=16,
                        fill=(25, 55, 85, 235), outline=(180, 140, 240, 220), width=4)
    # 两台柜顶标签灯带
    d.rounded_rectangle([430, 262, 610, 300], radius=8, fill=(40, 120, 90, 220))
    d.rounded_rectangle([630, 262, 810, 300], radius=8, fill=(90, 60, 150, 220))
    # 面板回路状态灯（多行小灯）
    for r in range(6):
        for c in range(4):
            lx, ly = 455 + c * 38, 340 + r * 46
            col = (110, 230, 160, 255) if (r + c) % 3 else (235, 170, 70, 255)
            d.ellipse([lx, ly, lx + 18, ly + 18], fill=col)
            d.line([lx + 24, ly + 9, lx + 40, ly + 9], fill=(90, 150, 190, 160), width=3)
    for r in range(6):
        for c in range(4):
            lx, ly = 655 + c * 38, 340 + r * 46
            col = (180, 140, 240, 255) if r % 2 else (235, 170, 70, 255)
            d.ellipse([lx, ly, lx + 18, ly + 18], fill=col)
            d.line([lx + 24, ly + 9, lx + 40, ly + 9], fill=(90, 150, 190, 160), width=3)

    # ---- CRT 图形显示大屏（右上）----
    d.rounded_rectangle([880, 250, 1470, 620], radius=18,
                        fill=(12, 32, 58, 240), outline=(120, 200, 240, 230), width=5)
    # 屏内楼层平面网格 + 报警点高亮
    for gy in range(300, 600, 60):
        d.line([(920, gy), (1430, gy)], fill=(70, 120, 160, 120), width=2)
    for gx in range(940, 1440, 70):
        d.line([(gx, 285), (gx, 600)], fill=(70, 120, 160, 120), width=2)
    for (ax, ay) in [(1010, 360), (1180, 420), (1350, 330), (1290, 540)]:
        node(d, ax, ay, 12, (255, 110, 90, 255))
    d.text((930, 265), "CRT GRAPHIC DISPLAY", font=font(20, True), fill=(150, 210, 245, 255))

    # ---- 绿色信号光带：楼层探测器 -> 报警主机 ----
    for fy in [300, 460, 620]:
        glow_line(d, [(340, fy - 20), (385, fy - 20), (385, 560), (428, 560)],
                  (80, 220, 150, 255), width=4, glow=16)
    # ---- 红色联动光带：联动控制器 -> CRT / 消防设备 ----
    glow_line(d, [(812, 560), (850, 560), (850, 460), (878, 460)],
              (240, 120, 90, 255), width=5, glow=20)
    # 联动输出箭头指向大屏下半（消防设备示意）
    for ox in [960, 1140, 1320]:
        d.rounded_rectangle([ox - 55, 700, ox + 55, 760], radius=10,
                            fill=(45, 35, 60, 220), outline=(240, 140, 100, 220), width=3)
        d.text((ox - 42, 718), "联动模块", font=font(18), fill=(255, 190, 160, 255))
        glow_line(d, [(720, 900), (720, 820), (ox, 820), (ox, 762)],
                  (230, 130, 90, 230), width=3, glow=14)

    img.paste(Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB"))
    return img


def add_title(img):
    """叠加标题与副标题：深色半透明圆角底衬 + 白字，保证对比度。"""
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    d.rounded_rectangle([70, 60, 1140, 250], radius=28, fill=(6, 18, 38, 200))
    d.text((110, 92), "火灾自动报警系统", font=font(76, True), fill=(255, 255, 255, 255))
    d.line([(112, 190), (1080, 190)], fill=(120, 200, 240, 180), width=4)
    d.text((112, 205), "自动识别 · 声光警报 · 消防联动 —— 火情下的建筑总调度",
           font=font(30), fill=(180, 220, 245, 255))
    # 右下角标注示意图
    d.rounded_rectangle([1230, 940, 1470, 990], radius=14, fill=(6, 18, 38, 170))
    d.text((1250, 950), "示意图 · 非实物", font=font(24), fill=(200, 220, 235, 255))
    return Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")


def main():
    img = gradient_bg()
    # 轻微柔化场景层再叠加，营造辉光氛围（教学：GaussianBlur 做背景辉光）
    scene = draw_scene(img)
    scene = scene.filter(ImageFilter.GaussianBlur(0.4))
    img = add_title(scene)
    path = os.path.join(OUT, "cover.png")
    img.save(path, "PNG")
    print("saved:", path, img.size)


if __name__ == "__main__":
    main()
