# -*- coding: utf-8 -*-
"""电气火灾监控系统产品综述 —— 封面图（程序化生成，无 AI 位图/无水印）

构图：深蓝渐变背景 + 左侧低压配电室（一级配电柜 + 剩余电流互感器 + 电缆接头测温探头）
      + 中部故障电弧波形示意（带半周期计数标注）
      + 绿色信号光带汇聚到电气火灾监控设备 + 右侧消防控制室图形显示大屏。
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
    """在底图上画主体场景：配电柜 + 互感器 + 电弧波形 + 汇聚光带 + 大屏。"""
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    # ---- 地面（透视示意）----
    d.polygon([(0, 930), (W, 930), (W, H), (0, H)], fill=(30, 70, 110, 80))
    for x in range(0, W, 100):
        d.line([(x, 985), (x + 50, 985)], fill=(120, 165, 200, 45), width=4)

    # ---- 左侧低压配电柜 ----
    d.rounded_rectangle([70, 340, 400, 900], radius=16,
                        fill=(26, 58, 92, 235), outline=(120, 170, 210, 200), width=4)
    d.text((95, 370), "低压配电柜", font=font(30, True), fill=(220, 238, 250, 255))
    # 柜内三相母线与出线
    for i, yy in enumerate([470, 560, 650]):
        d.line([(100, yy), (370, yy)], fill=(150, 195, 225, 180), width=6)
        d.text((105, yy - 40), "L" + str(i + 1), font=font(22), fill=(170, 205, 235, 255))
        # 测温探头（接头处橙色光点）
        node(d, 340, yy, 8, (255, 170, 90, 255))

    # ---- 剩余电流互感器（环形，穿四线）----
    cx, cy, r = 235, 760, 58
    for rr in [r, r - 14]:
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr],
                  outline=(110, 220, 170, 240), width=10)
    d.text((cx - 70, cy + r + 12), "剩余电流互感器 (穿 L1/L2/L3/N)",
           font=font(20), fill=(150, 235, 195, 255))
    # 四线穿过互感器
    for dx in [-24, -8, 8, 24]:
        d.line([(cx + dx, cy - 95), (cx + dx, cy + 95)],
               fill=(150, 195, 225, 170), width=3)

    # ---- 中部故障电弧波形示意 ----
    ax0, ay, aw = 470, 590, 520
    d.text((ax0, ay - 120), "故障电弧波形 (半周期计数)",
           font=font(28, True), fill=(230, 200, 255, 255))
    d.line([(ax0, ay), (ax0 + aw, ay)], fill=(120, 160, 200, 120), width=2)
    # 正弦波 + 电弧畸变尖峰
    pts = []
    for k in range(0, aw, 4):
        val = math.sin(k / 26.0) * 55
        spike = 0
        if k in range(120, 150) or k in range(300, 330):
            spike = 45 * math.sin(k * 1.7)
        pts.append((ax0 + k, ay - val - spike))
    glow_line(d, pts, (200, 140, 255, 230), width=3, glow=10)
    # 修复：原标注放在波形下方 (ay+70) 被绿色汇聚光带与监控设备框遮挡、末尾截断；
    # 移到波形上方空白区（标题下一行），避开所有光带与框。
    d.text((ax0 + 40, ay - 82), "畸变半周期 >=14 / 1s -> 30s 内报警",
           font=font(20), fill=(220, 185, 255, 255))

    # ---- 绿色信号光带：三路探测汇聚到监控设备 ----
    gx, gy = 940, 720
    d.rounded_rectangle([gx - 90, gy - 60, gx + 90, gy + 60], radius=14,
                        fill=(20, 70, 60, 235), outline=(110, 225, 170, 230), width=4)
    d.text((gx - 66, gy - 30), "电气火灾", font=font(26, True), fill=(220, 255, 235, 255))
    d.text((gx - 66, gy + 8), "监控设备", font=font(26, True), fill=(220, 255, 235, 255))
    glow_line(d, [(380, 760), (620, 760), (620, gy), (gx - 92, gy)],
              (80, 220, 150, 255), width=4, glow=16)
    glow_line(d, [(340, 560), (700, 560), (700, gy - 30), (gx - 92, gy - 30)],
              (80, 220, 150, 255), width=4, glow=16)
    glow_line(d, [(ax0 + aw, ay), (820, ay), (820, gy + 30), (gx - 92, gy + 30)],
              (80, 220, 150, 255), width=4, glow=16)

    # ---- 右侧消防控制室图形显示大屏 ----
    d.rounded_rectangle([1120, 300, 1490, 620], radius=14,
                        fill=(16, 40, 70, 235), outline=(130, 180, 220, 220), width=5)
    d.rectangle([1116, 640, 1140, 700], fill=(60, 90, 120, 235))
    d.text((1145, 318), "消防控制室 · 图形显示", font=font(26, True), fill=(210, 235, 252, 255))
    # 屏内楼层平面 + 报警点位
    for fy in [410, 480, 550]:
        d.line([(1150, fy), (1460, fy)], fill=(90, 140, 180, 150), width=3)
        for dx in [1190, 1310, 1420]:
            node(d, dx, fy - 22, 5, (255, 140, 90, 255))
    # 蓝色上传链路：监控设备 -> 大屏
    glow_line(d, [(gx + 92, gy), (1060, gy), (1060, 700), (1110, 700)],
              (90, 170, 240, 255), width=5, glow=18)
    d.text((1130, 760), "信息上传消防控制室", font=font(20), fill=(150, 200, 240, 255))
    # 只报警不跳闸标注
    d.rounded_rectangle([1120, 830, 1470, 900], radius=12,
                        fill=(60, 40, 20, 210), outline=(255, 170, 90, 220), width=3)
    d.text((1140, 848), "只报警 · 不跳闸 · 由人处置",
           font=font(24, True), fill=(255, 205, 150, 255))

    img.paste(Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB"))
    return img


def add_title(img):
    """叠加标题与副标题：深色半透明圆角底衬 + 白字，保证对比度。"""
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    d.rounded_rectangle([70, 60, 1180, 250], radius=28, fill=(6, 18, 38, 200))
    d.text((110, 92), "电气火灾监控系统", font=font(76, True), fill=(255, 255, 255, 255))
    d.line([(112, 190), (1120, 190)], fill=(120, 200, 240, 180), width=4)
    d.text((112, 205), "剩余电流 · 线缆测温 · 故障电弧 —— 电弧成灾前的线路体检医生",
           font=font(29), fill=(180, 220, 245, 255))
    # 右下角标注示意图
    d.rounded_rectangle([1230, 940, 1470, 990], radius=14, fill=(6, 18, 38, 170))
    d.text((1250, 950), "示意图 · 非实物", font=font(24), fill=(200, 220, 235, 255))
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
