# -*- coding: utf-8 -*-
"""防火门监控器产品综述 —— 封面图（程序化生成，无 AI 位图/无水印）

构图：深蓝渐变背景 + 左侧疏散走道（常开防火门由电磁门吸保持敞开 + 闭门器 + 门磁）
      + 中部常闭防火门（保持关闭标识）+ 绿色信号光带汇聚到楼层分机
      + 右侧消防控制室监控器大屏 + 红色联动闭门光带。
封面文字用 PIL 叠加「深色半透明圆角底衬 + 白字」，保证对比度。

Python 教学要点：
  - PIL 的 ImageDraw.rounded_rectangle 画圆角矩形/底衬；
  - 逐行填充实现垂直渐变（O(H) 而非 O(W*H)，更高效）；
  - Image.alpha_composite 把半透明图层叠回底图（RGBA 混合）；
  - draw.arc / draw.line / draw.ellipse 画弧线、折线与光点；
  - 同一函数内复用 font(size, bold) 缓存不同字号，避免重复加载字体。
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
    """在底图上画主体场景：走道两樘门 + 汇聚光带 + 分机 + 控制室大屏。"""
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    # ---- 地面（透视示意）----
    d.polygon([(0, 930), (W, 930), (W, H), (0, H)], fill=(30, 70, 110, 80))
    for x in range(0, W, 100):
        d.line([(x, 985), (x + 50, 985)], fill=(120, 165, 200, 45), width=4)

    # ---- 左侧：常开防火门（电磁门吸保持敞开）----
    d.rounded_rectangle([55, 330, 470, 900], radius=14,
                        fill=(24, 54, 88, 220), outline=(120, 170, 210, 180), width=3)
    d.text((80, 352), "疏散走道", font=font(26, True), fill=(215, 235, 250, 255))
    # 门框 + 敞开的门扇（用斜四边形表示开启状态）
    d.rectangle([110, 430, 130, 860], fill=(150, 190, 220, 220))
    d.polygon([(130, 430), (330, 480), (330, 830), (130, 860)],
              fill=(38, 78, 118, 235), outline=(150, 195, 225, 220))
    # 电磁门吸（墙上的小方块）+ 吸板
    d.rounded_rectangle([345, 560, 395, 610], radius=8,
                        fill=(60, 40, 30, 240), outline=(255, 170, 90, 230), width=3)
    d.text((352, 620), "电磁门吸", font=font(18), fill=(255, 200, 150, 255))
    # 闭门器（门扇顶部）
    d.rounded_rectangle([150, 445, 300, 470], radius=6,
                        fill=(90, 120, 150, 240), outline=(180, 210, 235, 220), width=2)
    d.text((155, 415), "闭门器", font=font(18), fill=(190, 220, 245, 255))
    # 门磁（门框侧）
    node(d, 132, 700, 9, (110, 225, 170, 255))
    d.text((70, 880), "常开门：释放器+门磁+闭门器",
           font=font(19), fill=(150, 235, 195, 255))

    # ---- 中部：常闭防火门（保持关闭）----
    d.rounded_rectangle([510, 470, 830, 900], radius=14,
                        fill=(22, 50, 82, 220), outline=(120, 170, 210, 180), width=3)
    d.rectangle([560, 520, 660, 860], fill=(40, 82, 122, 240),
                outline=(160, 200, 230, 220), width=2)
    d.text((690, 560), "常闭门", font=font(24, True), fill=(215, 235, 250, 255))
    # 「保持防火门关闭」标识牌
    # 修复：原标牌 [680,610,815,675] 右上角被红色联动光带擦过，
    # 且「开闭/故障状态」文字压在标牌上；标牌左移 30px 避开红线，说明文字另移。
    d.rounded_rectangle([650, 610, 785, 675], radius=8,
                        fill=(70, 55, 25, 230), outline=(255, 195, 100, 230), width=2)
    d.text((658, 632), "保持防火门", font=font(18, True), fill=(255, 220, 150, 255))
    node(d, 662, 780, 8, (110, 225, 170, 255))
    d.text((520, 875), "常闭门：门磁+闭门器（双扇加顺序器）",
           font=font(16), fill=(150, 235, 195, 255))

    # ---- 绿色信号光带：两樘门状态汇聚到楼层分机 ----
    gx, gy = 1010, 790
    d.rounded_rectangle([gx - 80, gy - 55, gx + 80, gy + 55], radius=14,
                        fill=(20, 70, 60, 235), outline=(110, 225, 170, 230), width=4)
    d.text((gx - 60, gy - 28), "楼层", font=font(26, True), fill=(220, 255, 235, 255))
    d.text((gx - 60, gy + 8), "监控分机", font=font(24, True), fill=(220, 255, 235, 255))
    glow_line(d, [(395, 700), (700, 700), (700, gy - 25), (gx - 82, gy - 25)],
              (80, 220, 150, 255), width=4, glow=16)
    glow_line(d, [(662, 780), (860, 780), (860, gy + 25), (gx - 82, gy + 25)],
              (80, 220, 150, 255), width=4, glow=16)
    d.text((705, 700), "开闭 / 故障状态", font=font(18), fill=(150, 235, 195, 255))

    # ---- 红色联动闭门光带（分机 -> 常开门，标火灾时关闭）----
    # 修复：原路径 (928,745)->(500,330)->(330,470) 斜穿「常闭门」标注造成压字；
    # 改走常闭门框上方 (y=300) 再垂直下到电磁门吸，完全避开中部文字。
    glow_line(d, [(gx - 82, gy - 45), (900, 300), (370, 300), (370, 558)],
              (255, 100, 90, 230), width=3, glow=14)
    d.text((520, 268), "火灾联动：关闭全部常开门", font=font(19, True),
           fill=(255, 150, 140, 255))

    # ---- 右侧消防控制室监控器大屏 ----
    d.rounded_rectangle([1160, 330, 1510, 640], radius=14,
                        fill=(16, 40, 70, 235), outline=(130, 180, 220, 220), width=5)
    d.rectangle([1156, 655, 1180, 715], fill=(60, 90, 120, 235))
    d.text((1185, 350), "消防控制室 · 防火门监控器", font=font(24, True),
           fill=(210, 235, 252, 255))
    # 屏内楼层门状态列表（绿点=关，橙点=开，红点=故障）
    d.text((1185, 400), "F12  常开 6 / 常闭 30", font=font(18), fill=(180, 215, 240, 255))
    d.text((1185, 440), "F11  常开 6 / 常闭 30", font=font(18), fill=(180, 215, 240, 255))
    for fy, color in [(500, (110, 225, 170, 255)), (540, (255, 180, 90, 255)),
                      (580, (255, 100, 90, 255))]:
        node(d, 1195, fy + 8, 5, color)
    d.text((1220, 492), "关门到位 / 反馈", font=font(17), fill=(150, 235, 195, 255))
    d.text((1220, 532), "常开门异常开启", font=font(17), fill=(255, 205, 150, 255))
    d.text((1220, 572), "门磁 / 线路故障", font=font(17), fill=(255, 160, 150, 255))
    # 蓝色上传链路：分机 -> 大屏
    glow_line(d, [(gx + 82, gy), (1090, gy), (1090, 700), (1150, 700)],
              (90, 170, 240, 255), width=5, glow=18)
    d.text((1165, 760), "部位化上传消防控制室", font=font(18), fill=(150, 200, 240, 255))
    # 底部标注：反馈到位 ≠ 关严挡烟
    d.rounded_rectangle([1130, 830, 1490, 905], radius=12,
                        fill=(60, 40, 20, 210), outline=(255, 170, 90, 220), width=3)
    d.text((1150, 852), "反馈到位 ≠ 关严挡烟", font=font(24, True),
           fill=(255, 205, 150, 255))

    img.paste(Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB"))
    return img


def add_title(img):
    """叠加标题与副标题：深色半透明圆角底衬 + 白字，保证对比度。"""
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    d.rounded_rectangle([70, 60, 1250, 250], radius=28, fill=(6, 18, 38, 200))
    d.text((110, 92), "防火门监控器", font=font(76, True), fill=(255, 255, 255, 255))
    d.line([(112, 190), (1190, 190)], fill=(120, 200, 240, 180), width=4)
    d.text((112, 205), "开闭状态 · 火灾联动闭门 · 到位反馈 —— 防火分隔的最后一道门",
           font=font(27), fill=(180, 220, 245, 255))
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
