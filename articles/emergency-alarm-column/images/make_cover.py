# -*- coding: utf-8 -*-
"""紧急报警柱产品综述 —— 封面图（程序化生成，无 AI 位图/无水印）

构图：深蓝渐变背景 + 校园步道旁一根紧急报警柱
      （柱身中部红色 SOS 按键 + 对讲喇叭 + 顶部广角摄像头与红蓝爆闪警灯）
      + 按下按键后的绿色（有线）与蓝色（4G）双链路光带
      + 汇聚到监控中心大屏，值班员与现场双向对讲。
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
    """在底图上画主体场景：报警柱 + 双链路光带 + 监控中心大屏。"""
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    # ---- 地面步道（透视示意）----
    d.polygon([(0, 900), (W, 900), (W, H), (0, H)], fill=(30, 70, 110, 90))
    # 步道中线虚线
    for x in range(0, W, 90):
        d.line([(x, 960), (x + 45, 960)], fill=(120, 165, 200, 60), width=4)

    # ---- 报警柱（画面左中）----
    cx, base_y = 470, 900
    pole_w = 46
    pole_top = 340
    # 柱身（渐变灰蓝金属）
    d.rounded_rectangle([cx - pole_w // 2, pole_top, cx + pole_w // 2, base_y],
                        radius=14, fill=(198, 214, 230, 255), outline=(150, 175, 200, 255), width=3)
    # 柱身内侧高光
    d.rounded_rectangle([cx - pole_w // 2 + 6, pole_top + 6, cx - 6, base_y - 6],
                        radius=8, fill=(225, 236, 246, 160))
    # 基座
    d.rounded_rectangle([cx - 60, base_y - 14, cx + 60, base_y + 10],
                        radius=8, fill=(120, 145, 170, 255))

    # 顶部摄像头（横杆 + 半球罩）
    d.line([(cx, pole_top + 10), (cx, pole_top - 40)], fill=(170, 190, 210, 255), width=10)
    d.rounded_rectangle([cx - 78, pole_top - 96, cx + 78, pole_top - 40],
                        radius=18, fill=(60, 82, 108, 255), outline=(120, 160, 195, 255), width=3)
    d.ellipse([cx + 40, pole_top - 82, cx + 72, pole_top - 54], fill=(25, 40, 60, 255))
    d.ellipse([cx + 50, pole_top - 76, cx + 58, pole_top - 68], fill=(150, 220, 255, 255))

    # 红蓝爆闪警灯（柱顶两侧）
    d.rounded_rectangle([cx - 96, pole_top - 30, cx - 60, pole_top + 6],
                        radius=8, fill=(230, 40, 60, 230))
    d.rounded_rectangle([cx + 60, pole_top - 30, cx + 96, pole_top + 6],
                        radius=8, fill=(40, 110, 240, 230))
    # 警灯辉光
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(gl)
    gd.ellipse([cx - 130, pole_top - 64, cx - 26, pole_top + 40], fill=(230, 40, 60, 55))
    gd.ellipse([cx + 26, pole_top - 64, cx + 130, pole_top + 40], fill=(40, 110, 240, 55))
    gl = gl.filter(ImageFilter.GaussianBlur(18))
    overlay = Image.alpha_composite(overlay, gl)
    d = ImageDraw.Draw(overlay)

    # SOS 按键（柱身中部，红色圆形 + 白字）
    by = 585
    d.ellipse([cx - 40, by - 40, cx + 40, by + 40], fill=(15, 30, 50, 255), outline=(255, 90, 90, 255), width=4)
    d.ellipse([cx - 30, by - 30, cx + 30, by + 30], fill=(225, 45, 60, 255))
    sos = font(26, bold=True)
    d.text((cx, by), "SOS", font=sos, fill=(255, 255, 255, 255), anchor="mm")
    # 按键提示灯（绿）
    d.ellipse([cx - 12, by + 62, cx + 12, by + 86], fill=(40, 220, 140, 255))

    # 对讲喇叭（柱身下部，网孔）
    d.rounded_rectangle([cx - 34, by + 130, cx + 34, by + 205], radius=8,
                        fill=(70, 90, 115, 255), outline=(150, 175, 200, 255), width=2)
    for yy in range(by + 140, by + 200, 12):
        d.line([(cx - 24, yy), (cx + 24, yy)], fill=(120, 145, 170, 255), width=2)

    # ---- 双链路光带：从柱顶/柱身汇聚到右侧监控中心大屏 ----
    # 绿色 = 有线；蓝色 = 4G
    screen_cx, screen_cy = 1180, 520
    glow_line(d, [(cx + 40, by), (cx + 260, by - 40), (820, 470), (1010, screen_cy)],
              (60, 220, 150, 255), width=6, glow=26)   # 有线（绿）
    glow_line(d, [(cx + 40, pole_top - 60), (cx + 280, pole_top - 20), (860, 560), (1010, screen_cy + 40)],
              (90, 170, 255, 255), width=6, glow=26)   # 4G（蓝）
    # 链路节点光点
    for (nx, ny, col) in [(cx + 260, by - 40, (60, 220, 150, 255)),
                           (820, 470, (60, 220, 150, 255)),
                           (cx + 280, pole_top - 20, (90, 170, 255, 255)),
                           (860, 560, (90, 170, 255, 255))]:
        node(d, nx, ny, 7, col)

    # ---- 监控中心大屏 ----
    d.rounded_rectangle([1010, 380, 1420, 700], radius=18,
                        fill=(16, 34, 58, 255), outline=(90, 140, 190, 255), width=4)
    # 屏幕内分区
    d.line([(1010, 470), (1420, 470)], fill=(60, 100, 145, 255), width=2)
    d.line([(1240, 470), (1240, 700)], fill=(60, 100, 145, 255), width=2)
    # 屏幕左上：现场画面缩略（报警柱点位）
    d.rounded_rectangle([1040, 400, 1210, 460], radius=8, fill=(30, 60, 92, 255))
    d.text((1125, 430), "现场画面", font=font(20), fill=(150, 200, 240, 255), anchor="mm")
    # 屏幕右上：点位与状态
    d.text((1330, 425), "柱号点位 / 在线", font=font(20), fill=(120, 230, 170, 255), anchor="mm")
    # 屏幕左下：警情条目
    for i, t in enumerate(["报警时间", "柱号 / 位置", "视频对讲"]):
        d.text((1050, 510 + i * 56), t, font=font(20), fill=(170, 205, 235, 255), anchor="lm")
    # 屏幕右下：值班员头像与对讲
    d.ellipse([1280, 520, 1380, 620], fill=(60, 100, 145, 255))
    d.text((1330, 570), "值班员", font=font(20), fill=(220, 235, 250, 255), anchor="mm")
    d.text((1330, 650), "双向对讲", font=font(20, bold=True), fill=(120, 230, 170, 255), anchor="mm")

    # 屏幕辉光
    scr_gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scr_gl)
    sd.rounded_rectangle([1000, 370, 1430, 710], radius=24, fill=(60, 140, 210, 40))
    scr_gl = scr_gl.filter(ImageFilter.GaussianBlur(22))
    overlay = Image.alpha_composite(overlay, scr_gl)

    return overlay


def add_title(img):
    """叠加标题：深色半透明圆角底衬 + 白字，保证对比度。"""
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    # 主标题底衬
    d.rounded_rectangle([80, 70, 1456, 250], radius=28, fill=(4, 14, 30, 185))
    main = "紧急报警柱"
    sub = "一键触发 · 视频联动 · 双向对讲 — 把求助直达监控中心"
    d.text((W // 2, 138), main, font=font(88, bold=True), fill=(255, 255, 255, 255), anchor="mm")
    d.text((W // 2, 215), sub, font=font(30), fill=(165, 215, 250, 255), anchor="mm")
    # 右下角小标注
    d.rounded_rectangle([1120, 920, 1470, 985], radius=14, fill=(4, 14, 30, 150))
    d.text((1295, 952), "示意概念图 · 参数以标准与实测为准", font=font(18),
           fill=(180, 205, 230, 255), anchor="mm")
    return Image.alpha_composite(img, overlay)


def main():
    """流程：渐变底 → 场景层 → 标题层 → 保存。"""
    img = gradient_bg().convert("RGBA")
    img = Image.alpha_composite(img, draw_scene(img))
    img = add_title(img)
    out = os.path.join(OUT, "cover.png")
    img.convert("RGB").save(out, "PNG")
    print("saved:", out, "size:", img.size)


if __name__ == "__main__":
    main()
