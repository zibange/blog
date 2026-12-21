# -*- coding: utf-8 -*-
"""消防应急照明与疏散指示系统产品综述 —— 封面图（程序化生成，无 AI 位图/无水印）

构图：深蓝渐变背景 + 左侧疏散走道（顶部持续照明灯 + 低位墙面方向标志灯 + 地面连续标志灯）
      + 右侧配电间集中电源与配电箱 + 绿色应急供电光带送到末端灯具
      + 红色火灾联动光带触发方向标志灯动态改向 + 远处消防控制室图形显示装置。
封面文字用 PIL 叠加「深色半透明圆角底衬 + 白字」，保证对比度。

Python 教学要点：
  - PIL 的 ImageDraw.rounded_rectangle 画圆角矩形/底衬；
  - 逐行填充实现垂直渐变（O(H) 而非 O(W*H)，更高效）；
  - Image.alpha_composite 把半透明图层叠回底图（RGBA 混合）；
  - draw.arc / draw.line / draw.polygon 画弧线、折线与多边形；
  - 同一函数内复用 font(size, bold) 缓存不同字号，避免重复加载字体。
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
    """画一个数据节点光点：外圈柔光 + 内芯亮点。"""
    for rr, a in [(r * 2.2, 30), (r * 1.4, 70), (r, 210)]:
        draw.ellipse([cx - rr, cy - rr, cx + rr, cy + rr],
                     fill=(color[0], color[1], color[2], a))


def draw_scene(img):
    """在底图上画主体场景：疏散走道 + 三类灯具 + 配电间 + 控制室大屏。"""
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    # ---- 地面（透视示意）----
    d.polygon([(0, 930), (W, 930), (W, H), (0, H)], fill=(30, 70, 110, 80))
    for x in range(0, W, 100):
        d.line([(x, 985), (x + 50, 985)], fill=(120, 165, 200, 45), width=4)

    # ---- 左侧：疏散走道框 ----
    d.rounded_rectangle([50, 330, 700, 900], radius=14,
                        fill=(24, 54, 88, 220), outline=(120, 170, 210, 180), width=3)
    # 修复：原标题放在 (78,352) 被顶部照明灯的光晕压住；移到框右上角避开光源。
    d.text((565, 360), "疏散走道", font=font(26, True), fill=(215, 235, 250, 255))

    # 顶部持续型照明灯（发光）
    d.rounded_rectangle([150, 380, 330, 415], radius=8,
                        fill=(200, 230, 250, 235), outline=(235, 248, 255, 255), width=2)
    node(d, 240, 425, 26, (230, 245, 255, 255))
    for r in [70, 110, 150]:
        d.arc([240 - r, 425 - r // 2, 240 + r, 425 + r // 2],
              start=200, end=340, fill=(200, 230, 250, 60), width=3)
    d.text((120, 440), "持续照明灯", font=font(18), fill=(200, 228, 250, 255))

    # 低位墙面方向标志灯（绿色箭头，1 m 以下）
    d.rounded_rectangle([90, 690, 300, 770], radius=8,
                        fill=(16, 70, 50, 245), outline=(110, 225, 170, 235), width=3)
    d.text((115, 705), "安全出口 ->", font=font(22, True), fill=(150, 255, 200, 255))
    d.text((115, 740), "低位方向标志灯", font=font(17), fill=(150, 220, 185, 255))
    node(d, 300, 730, 10, (110, 240, 170, 255))

    # 地面连续型标志灯（间距 <=3 m）
    for gx in [360, 460, 560, 640]:
        d.rounded_rectangle([gx, 850, gx + 55, 880], radius=6,
                            fill=(16, 70, 50, 235), outline=(110, 225, 170, 230), width=2)
        d.text((gx + 8, 853), "->", font=font(18, True), fill=(150, 255, 200, 255))
    # 修复：说明文字原 y=900 与灯框底 885 / 走道框底 900 挤在一起；下移到 905。
    d.text((360, 905), "地面连续型标志灯（间距<=3 m）",
           font=font(17), fill=(150, 235, 195, 255))

    # 出口标志灯（门上方）
    # 修复：原框高 60 放不下「安全出口」大字+「出口标志灯」小字两行（重叠且被框底压）；
    # 框高加到 78，大字 y=486、小字 y=524，行距拉开。
    d.rounded_rectangle([400, 474, 640, 552], radius=8,
                        fill=(16, 70, 50, 245), outline=(110, 225, 170, 235), width=3)
    d.text((430, 482), "安全出口", font=font(24, True), fill=(150, 255, 200, 255))
    d.text((435, 522), "出口标志灯", font=font(15), fill=(150, 220, 185, 255))

    # ---- 右侧：配电间集中电源 + 配电箱 ----
    px, py = 880, 700
    d.rounded_rectangle([px - 110, py - 120, px + 150, py + 120], radius=14,
                        fill=(20, 45, 75, 235), outline=(130, 180, 220, 200), width=3)
    d.text((px - 95, py - 105), "配电间", font=font(22, True), fill=(210, 235, 252, 255))
    d.rounded_rectangle([px - 80, py - 60, px + 20, py + 30], radius=8,
                        fill=(30, 60, 95, 240), outline=(120, 200, 245, 220), width=2)
    d.text((px - 72, py - 42), "集中电源", font=font(18), fill=(180, 220, 250, 255))
    d.text((px - 72, py - 10), "<=5 kW", font=font(16), fill=(150, 200, 240, 255))
    d.rounded_rectangle([px + 40, py - 60, px + 130, py + 30], radius=8,
                        fill=(30, 60, 95, 240), outline=(120, 200, 245, 220), width=2)
    d.text((px + 48, py - 42), "配电箱", font=font(18), fill=(180, 220, 250, 255))
    d.text((px + 48, py - 10), "A型<=8路", font=font(16), fill=(150, 200, 240, 255))
    d.text((px - 95, py + 55), "A型<=36V / B型>36V",
           font=font(16), fill=(150, 200, 240, 255))
    d.text((px - 95, py + 85), "回路不装漏保", font=font(16), fill=(255, 180, 150, 255))

    # 绿色应急供电光带：配电间 -> 末端灯具
    glow_line(d, [(px - 80, py - 15), (720, py - 15), (720, 730), (310, 730)],
              (80, 220, 150, 255), width=4, glow=16)
    d.text((600, 660), "主电断开 -> 应急供电", font=font(17), fill=(150, 235, 195, 255))
    glow_line(d, [(px - 80, py + 5), (700, py + 5), (700, 870), (665, 870)],
              (80, 220, 150, 255), width=3, glow=14)

    # 红色火灾联动光带：报警 -> 标志灯改向
    d.rounded_rectangle([1040, 300, 1240, 400], radius=12,
                        fill=(70, 30, 30, 235), outline=(255, 120, 110, 230), width=3)
    d.text((1060, 318), "火灾报警联动", font=font(20, True), fill=(255, 175, 165, 255))
    d.text((1060, 355), "可变型标志灯改向", font=font(17), fill=(255, 205, 195, 255))
    glow_line(d, [(1040, 350), (820, 350), (820, 505), (645, 505)],
              (255, 100, 90, 235), width=3, glow=14)
    d.text((830, 320), "避开火源，指向安全出口", font=font(18, True),
           fill=(255, 165, 150, 255))

    # ---- 消防控制室图形显示大屏 ----
    d.rounded_rectangle([1160, 470, 1510, 730], radius=14,
                        fill=(16, 40, 70, 235), outline=(130, 180, 220, 220), width=5)
    d.text((1185, 490), "消防控制室 · 图形显示", font=font(22, True),
           fill=(210, 235, 252, 255))
    d.text((1185, 540), "持续工作时间三档", font=font(18), fill=(180, 215, 240, 255))
    d.text((1185, 580), ">100m 1.5h / 医疗 1.0h / 其他 0.5h",
           font=font(16), fill=(150, 200, 240, 255))
    for fy, color in [(640, (110, 225, 170, 255)), (680, (255, 180, 90, 255))]:
        node(d, 1195, fy + 8, 5, color)
    d.text((1220, 632), "照度达标 / 状态正常", font=font(16), fill=(150, 235, 195, 255))
    d.text((1220, 672), "灯具故障 / 电池到期", font=font(16), fill=(255, 205, 150, 255))
    glow_line(d, [(px + 150, py), (1090, py), (1090, 600), (1150, 600)],
              (90, 170, 240, 255), width=5, glow=18)
    d.text((1150, 760), "运行状态上传消防控制室", font=font(17), fill=(150, 200, 240, 255))

    # 底部标注：亮不等于够亮
    d.rounded_rectangle([1090, 830, 1490, 910], radius=12,
                        fill=(60, 40, 20, 215), outline=(255, 170, 90, 225), width=3)
    d.text((1110, 848), "灯亮 != 够亮", font=font(24, True), fill=(255, 205, 150, 255))
    d.text((1110, 882), "1 / 3 / 5 / 10 lx 断电实测", font=font(17),
           fill=(255, 220, 180, 255))

    img.paste(Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB"))
    return img


def add_title(img):
    """叠加标题与副标题：深色半透明圆角底衬 + 白字，保证对比度。"""
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    d.rounded_rectangle([70, 60, 1290, 250], radius=28, fill=(6, 18, 38, 200))
    d.text((110, 92), "消防应急照明与疏散指示系统", font=font(60, True),
           fill=(255, 255, 255, 255))
    d.line([(112, 190), (1230, 190)], fill=(120, 200, 240, 180), width=4)
    d.text((112, 205), "断电持续照明 · 按火情动态改向 —— 建筑里的生命导向系统",
           font=font(25), fill=(180, 220, 245, 255))
    # 右下角标注示意图
    d.rounded_rectangle([1300, 940, 1500, 990], radius=14, fill=(6, 18, 38, 170))
    d.text((1320, 950), "示意图 · 非实物", font=font(22), fill=(200, 220, 235, 255))
    return Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")


def main():
    img = gradient_bg()
    scene = draw_scene(img)
    scene = scene.filter(ImageFilter.GaussianBlur(0.4))
    img = add_title(scene)
    path = os.path.join(OUT, "cover.png")
    img.save(path, "PNG")
    print("saved:", path, img.size)


if __name__ == "__main__":
    main()
