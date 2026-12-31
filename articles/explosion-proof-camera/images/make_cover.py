# -*- coding: utf-8 -*-
"""防爆摄像机产品综述 —— 封面图（程序化生成，无 AI 位图 / 无水印）

构图（1536 x 1024）：
  - 深蓝渐变背景 + 网格底纹（石化装置区夜间空间感）；
  - 左侧危险区：0/1/2 区与 20/21/22 区、气体/粉尘/煤矿三类环境卡片；
  - 中部防爆摄像机本体：隔爆外壳 + 螺栓法兰 + 钢化防爆视窗 + 隔爆格兰，
    外围标出隔爆面与障碍物净距 IIA 10 / IIB 30 / IIC 40 mm 的红色强制标注；
  - 右侧安全区：隔离栅/安全区供电、光纤/钢管铠装、GB/T 28181 平台与检查台账；
  - 顶部深色半透明圆角底衬 + 白字标题；底部标准条与「示意图·非实物」标注。

Python 教学要点：
  - PIL 的 ImageDraw.rounded_rectangle 画圆角矩形与半透明底衬；
  - 逐行填充实现垂直渐变（O(H) 而非 O(W*H)，效率更高）；
  - Image.alpha_composite 将 RGBA 半透明图层叠回 RGB 底图（RGB 底图上直接画
    带 alpha 的白色会被当作纯白，必须先把底图转成 RGBA 再合成）；
  - font(size, bold) 用字典缓存已加载字体，避免循环里重复读 TTC 文件；
  - 用 helpers（card / glow_line / node / draw_camera）把重复绘图逻辑封装成函数。
"""
import os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.dirname(os.path.abspath(__file__))
W, H = 1536, 1024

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
    # 深蓝细网格（不用带 alpha 的白色，避免 RGB 底图出现亮白格）
    for x in range(0, W, 64):
        d.line([(x, 0), (x, H)], fill=(28, 60, 96), width=1)
    for y in range(0, H, 64):
        d.line([(0, y), (W, y)], fill=(28, 60, 96), width=1)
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


def card(d, x0, y0, x1, y1, title, sub, border, bg=(24, 46, 78, 225),
         ts=17, ss=13, title_col=(220, 238, 252, 255)):
    """封装「圆角卡片 + 标题 + 副标题」，统一边距与配色。"""
    d.rounded_rectangle([x0, y0, x1, y1], radius=8, fill=bg, outline=border, width=2)
    d.text((x0 + 14, y0 + 10), title, font=font(ts, True), fill=title_col)
    d.text((x0 + 14, y0 + 42), sub, font=font(ss), fill=(158, 204, 236, 255))


def draw_camera(d, cx, cy):
    """绘制隔爆摄像机本体：法兰螺栓 + 隔爆视窗 + 格兰 + 外圈障碍物净距标注。"""
    # 支架与墙体（右侧竖墙代表固体障碍物）
    d.rectangle([cx + 186, cy - 150, cx + 206, cy + 150], fill=(96, 120, 146, 230))
    # 法兰与立板之间的净距标注：40 mm（IIC），放在上方避开底部红色警示条
    d.line([(cx + 152, cy - 108), (cx + 186, cy - 108)], fill=(255, 176, 92, 255), width=3)
    d.text((cx + 108, cy - 142), "净距 >=40 mm", font=font(13, True), fill=(255, 196, 130, 255))

    # 隔爆主壳（横向圆柱 + 前端法兰）
    d.rounded_rectangle([cx - 150, cy - 86, cx + 150, cy + 86], radius=22,
                        fill=(60, 82, 108, 248), outline=(150, 200, 240, 255), width=3)
    d.rounded_rectangle([cx - 168, cy - 100, cx - 128, cy + 100], radius=10,
                        fill=(88, 112, 140, 255), outline=(190, 224, 250, 255), width=3)
    # 钢化防爆视窗（前端左侧）
    d.ellipse([cx - 178, cy - 62, cx - 118, cy + 62],
              fill=(32, 92, 140, 255), outline=(200, 235, 255, 255), width=3)
    d.ellipse([cx - 166, cy - 46, cx - 130, cy + 46],
              fill=(78, 186, 232, 230))
    # 法兰螺栓（上下各 4 颗，示意认证紧固件不可少装）
    for bx in [-108, -44, 20, 84]:
        for by in [-88, 74]:
            d.ellipse([cx + bx - 6, cy + by - 6, cx + bx + 6, cy + by + 6],
                      fill=(205, 222, 240, 255), outline=(80, 104, 130, 255), width=1)
    # 隔爆格兰（右侧出线）
    d.rounded_rectangle([cx + 148, cy - 20, cx + 186, cy + 20], radius=5,
                        fill=(118, 140, 164, 255), outline=(210, 230, 248, 255), width=2)
    d.line([(cx + 186, cy), (cx + 186, cy + 108)], fill=(18, 224, 160, 255), width=5)
    # 保护网（视窗前竖向栅栏）
    for gy in range(-40, 41, 20):
        d.line([(cx - 178, cy + gy), (cx - 118, cy + gy)], fill=(180, 210, 232, 190), width=2)
    # 隔爆腔内部文字
    d.text((cx - 92, cy - 42), "Ex db IIC T6 Gb", font=font(18, True), fill=(240, 248, 255, 255))
    d.text((cx - 92, cy - 6), "隔爆承压外壳 + 腔内置补光", font=font(13), fill=(168, 214, 244, 255))
    d.text((cx - 92, cy + 22), "隔爆接合面：耐爆 + 不传爆", font=font(13), fill=(168, 214, 244, 255))
    # 红色警示条（灯与 PoE 红线）
    d.rounded_rectangle([cx - 130, cy + 116, cx + 130, cy + 158], radius=7,
                        fill=(110, 28, 28, 220), outline=(255, 128, 110, 255), width=2)
    d.text((cx - 116, cy + 125), "补光须腔内置 / 普通 PoE 禁入危险区",
           font=font(13, True), fill=(255, 220, 210, 255))


def draw_scene(img):
    """在 RGBA 图层上绘制全部分组内容。"""
    d = ImageDraw.Draw(img, "RGBA")

    # 顶部标题底衬（y=28~128）与白字标题
    d.rounded_rectangle([34, 28, W - 34, 128], radius=14,
                        fill=(10, 24, 45, 215), outline=(88, 150, 210, 210), width=2)
    d.text((62, 42), "防爆摄像机产品综述", font=font(44, True), fill=(255, 255, 255, 255))
    d.text((64, 96), "隔爆接合面 · 能量边界 · 强标安装与检查 | 面向工程端",
           font=font(18), fill=(166, 212, 245, 255))

    # ---- 左列：危险环境（x=40~360）----
    d.text((54, 162), "爆炸性危险环境", font=font(21, True), fill=(122, 206, 255, 255))
    cards_left = [
        (190, 330, (255, 176, 92, 255), "气体 0 / 1 / 2 区", "IIA / IIB / IIC · Ga/Gb/Gc"),
        (350, 490, (255, 176, 92, 255), "粉尘 20 / 21 / 22 区", "IIIA/IIIB/IIIC · Da/Db/Dc"),
        (510, 650, (255, 128, 110, 255), "煤矿井下（I 类）", "防爆合格证 + MA 双证"),
    ]
    for y0, y1, col, title, sub in cards_left:
        card(d, 44, y0, 358, y1, title, sub, col)

    # ---- 中部：隔爆摄像机（x=430~1080）----
    d.text((560, 162), "隔爆摄像机本体", font=font(21, True), fill=(196, 164, 255, 255))
    draw_camera(d, 748, 440)

    # 中部下方净距强制条（y=680~820）
    d.rounded_rectangle([430, 680, 1080, 820], radius=10,
                        fill=(92, 30, 30, 210), outline=(255, 128, 110, 255), width=2)
    d.text((452, 694), "平面隔爆接合面与障碍物最小净距（GB 3836.15-2024 7.1.2 强制）",
           font=font(16, True), fill=(255, 220, 210, 255))
    for x, label, gas in [
        (452, "IIA >= 10 mm", "丙烷"),
        (662, "IIB >= 30 mm", "乙烯"),
        (872, "IIC >= 40 mm", "氢气"),
    ]:
        d.text((x, 736), label, font=font(20, True), fill=(255, 196, 130, 255))
        d.text((x, 770), gas, font=font(14), fill=(220, 180, 170, 255))

    # ---- 右列：安全区与合规（x=1140~1492）----
    d.text((1158, 162), "安全区与合规输出", font=font(21, True), fill=(90, 232, 176, 255))
    cards_right = [
        (190, 330, (18, 224, 160, 255), "隔离栅 / 安全区供电", "Uo<=Ui · Co>=Ci"),
        (350, 490, (122, 206, 255, 255), "光纤 / 钢管铠装回传", ">=3 m 引入段 · 进口接地"),
        (510, 650, (18, 224, 160, 255), "平台与检查台账", "GB/T 28181 · 初始/<=3 年检查"),
    ]
    for y0, y1, col, title, sub in cards_right:
        card(d, 1140, y0, 1492, y1, title, sub, col)

    # 绿色视频光带：摄像机 -> 安全区
    glow_line(d, [(930, 440), (1060, 440), (1060, 260), (1140, 260)],
              (18, 224, 160, 255), width=5)
    node(d, 1060, 440, 7, (18, 224, 160, 255))
    node(d, 1060, 260, 7, (18, 224, 160, 255))
    # 蓝色危险区输入箭头
    glow_line(d, [(358, 260), (410, 260), (410, 440), (556, 440)],
              (122, 206, 255, 255), width=4)
    node(d, 410, 260, 6, (122, 206, 255, 255))

    # 底部标准条（y=860~944）与「示意图·非实物」标注（y=960~1000）
    d.rounded_rectangle([34, 860, W - 34, 944], radius=10,
                        fill=(10, 24, 45, 210), outline=(88, 150, 210, 200), width=2)
    d.text((58, 874), "依据：GB 3836.15/16-2024（强制）· GB 50058-2014 · GB/T 3836.1/.2/.4/.22/.31-2021 · GB 50257-2014",
           font=font(16), fill=(180, 218, 246, 255))
    d.text((58, 908), "工程结论：隔爆不是不爆 · 证书绑定全套引入与视窗 · 净距与周期检查同等重要",
           font=font(16, True), fill=(255, 214, 160, 255))
    d.text((W - 250, 966), "示意图 · 非实物", font=font(15, True), fill=(150, 190, 224, 255))


def main():
    base = gradient_bg().convert("RGBA")
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_scene(overlay)
    out = Image.alpha_composite(base, overlay).convert("RGB")
    path = os.path.join(OUT, "cover.png")
    out.save(path, "PNG")
    print("saved:", path)


if __name__ == "__main__":
    main()
