# -*- coding: utf-8 -*-
"""监控拾音器产品综述 —— 封面图（程序化生成，无 AI 位图 / 无水印）

构图（1536 x 1024）：
  - 深蓝渐变背景 + 细网格底纹（夜间监控空间感）；
  - 左列「声学现场」：声源同心弧 + 1/r 衰减与 65 dB(A)@1 m / 背景 <=45 dB(A) 标注；
  - 中列「拾音器本体」：拾音头格栅 + 换能/前置/调理/传输/证据五段流水线；
  - 右列「编码与证据」：G.711/AAC、GB/T 28181、<=200 ms、>=30 日 + 原始哈希；
  - 底部红色合规条（799 号令禁装区与显著标识）+ 标准条与「示意图·非实物」标注。

Python 教学要点：
  - PIL.ImageDraw.rounded_rectangle 画圆角矩形与半透明底衬；
  - 逐行填充实现垂直渐变（O(H) 而非 O(W*H)，效率更高）；
  - Image.alpha_composite 将 RGBA 半透明图层叠回 RGB 底图（RGB 底图上直接画
    带 alpha 的白色会被当作纯白，必须先把底图转成 RGBA 再合成）；
  - font(size, bold) 用字典缓存已加载字体，避免循环里重复读 TTC 文件；
  - 把「卡片 / 流水线小框 / 发光弧线」封装成函数，统一坐标与边距。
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


def panel(d, x0, y0, x1, y1, title, border,
          bg=(20, 42, 72, 222), ts=19):
    """一列主面板：圆角半透明底 + 顶部标题。"""
    d.rounded_rectangle([x0, y0, x1, y1], radius=12, fill=bg, outline=border, width=2)
    d.text((x0 + 18, y0 + 14), title, font=font(ts, True), fill=(225, 240, 252, 255))
    d.line([(x0 + 18, y0 + 52), (x1 - 18, y0 + 52)], fill=border, width=1)


def chip(d, x0, y0, x1, y1, title, sub, border, bg=(32, 58, 92, 235)):
    """流水线小框：标题 + 一行副标题。"""
    d.rounded_rectangle([x0, y0, x1, y1], radius=8, fill=bg, outline=border, width=2)
    d.text((x0 + 7, y0 + 12), title, font=font(14, True), fill=(228, 242, 255, 255))
    d.text((x0 + 7, y0 + 36), sub, font=font(11), fill=(160, 205, 238, 255))


def draw_mic(d, cx, cy):
    """绘制拾音器本体：金属格栅头 + 机身 + 平衡/数字双出口。"""
    # 拾音头（上部格栅圆柱）
    d.rounded_rectangle([cx - 110, cy - 92, cx + 110, cy - 18], radius=18,
                        fill=(64, 92, 124, 250), outline=(165, 215, 245, 255), width=3)
    for gx in range(cx - 95, cx + 100, 18):
        d.line([(gx, cy - 82), (gx, cy - 28)], fill=(120, 160, 195, 255), width=2)
    # 机身（下部电路腔）
    d.rounded_rectangle([cx - 124, cy - 18, cx + 124, cy + 88], radius=14,
                        fill=(42, 70, 104, 250), outline=(150, 205, 240, 255), width=3)
    d.text((cx - 88, cy + 8), "ECM / MEMS 换能", font=font(15, True),
           fill=(215, 236, 252, 255))
    d.text((cx - 88, cy + 38), "<=100 Ω 低阻输出", font=font(13),
           fill=(150, 205, 238, 255))
    # 左右双出口：平衡模拟（蓝）与数字编码（紫）
    glow_line(d, [(cx - 124, cy + 48), (cx - 158, cy + 48)], (90, 190, 250, 255), 3, 10)
    glow_line(d, [(cx + 124, cy + 48), (cx + 158, cy + 48)], (180, 140, 250, 255), 3, 10)
    # 端口标签放在出口线外侧上方，避免压到机身（首版「数字」压在机身右缘）
    d.text((cx - 190, cy + 24), "平衡", font=font(12, True), fill=(140, 215, 255, 255))
    d.text((cx + 140, cy + 24), "数字", font=font(12, True), fill=(205, 175, 255, 255))


def main():
    base = gradient_bg().convert("RGBA")
    d = ImageDraw.Draw(base, "RGBA")

    # ---- 顶部标题底衬 ----
    d.rounded_rectangle([40, 36, W - 40, 165], radius=14,
                        fill=(10, 30, 58, 215), outline=(90, 165, 230, 220), width=2)
    d.text((66, 56), "监控拾音器产品综述", font=font(42, True), fill=(255, 255, 255, 255))
    d.text((68, 118), "把现场环境声转成可校时、可举证的原始音频 ｜ 面向工程端",
           font=font(19), fill=(160, 212, 246, 255))

    # ---- 左列：声学现场 ----
    panel(d, 48, 205, 430, 820, "① 声学现场", (95, 175, 240, 255))
    scx, scy = 239, 390
    for r, a in [(42, 220), (76, 165), (110, 115), (144, 70)]:
        d.arc([scx - r, scy - r, scx + r, scy + r], start=200, end=340,
              fill=(110, 205, 255, a), width=3)
    d.ellipse([scx - 26, scy - 26, scx + 26, scy + 26],
              fill=(255, 185, 90, 255), outline=(255, 225, 170, 255), width=3)
    d.text((scx - 42, scy + 40), "声源 65 dB(A)@1 m", font=font(14, True),
           fill=(255, 208, 145, 255))
    left_lines = [
        "背景噪声 <=45 dB(A)",
        "自由场声压按 1/r 衰减",
        "等效噪声级 <=40 dB(A)",
        "A 类语音 / B 类环境声",
        "指向性：全向 / 单向 / 双向",
    ]
    for i, line in enumerate(left_lines):
        d.text((72, 510 + i * 42), "· " + line, font=font(15), fill=(195, 225, 246, 255))
    d.rounded_rectangle([70, 730, 408, 796], radius=8,
                        fill=(92, 32, 32, 190), outline=(240, 120, 100, 255), width=2)
    d.text((84, 744), "声学覆盖没有「视线边界」", font=font(15, True),
           fill=(255, 190, 175, 255))
    d.text((84, 770), "禁装区须先排查，不靠灵敏度规避", font=font(12),
           fill=(245, 205, 195, 255))

    # ---- 中列：拾音器本体与五段流水线 ----
    panel(d, 460, 205, 1076, 820, "② 拾音器本体与声电链路", (110, 210, 175, 255))
    draw_mic(d, 768, 390)
    # 五段流水线小框（顶 590~700，与机身底 478 留 112 空隙）
    stages = [
        ("① 换能", "声压→电压"),
        ("② 前置", "低噪放大"),
        ("③ 调理", "AGC·降噪"),
        ("④ 传输", "平衡/编码"),
        ("⑤ 证据", "校时·哈希"),
    ]
    x0, bw, gap = 484, 104, 12
    for i, (title, sub) in enumerate(stages):
        sx = x0 + i * (bw + gap)
        chip(d, sx, 590, sx + bw, 700, title, sub, (110, 195, 245, 255))
        if i < 4:
            glow_line(d, [(sx + bw, 645), (sx + bw + gap, 645)],
                      (110, 205, 255, 255), 2, 8)
    d.text((486, 726), "GA/T 1758-2020：84 dB SPL 下 THD <=3%；连续工作 7 天；>=IP20",
           font=font(13), fill=(165, 215, 240, 255))
    d.text((486, 762), "降噪 A 类 SNRI 宜 >=3 dB；证据主通道须可关闭 AGC / 降噪",
           font=font(13), fill=(245, 195, 135, 255))

    # ---- 右列：编码与证据 ----
    panel(d, 1106, 205, 1488, 820, "③ 同步与证据链", (185, 145, 250, 255))
    rows = [
        ("编码兼容", "G.711 64 kbps / AAC", (110, 195, 245, 255)),
        ("联网封装", "GB/T 28181：PS + RTP", (110, 195, 245, 255)),
        ("音视频同步", "采集延时 <=200 ms", (110, 210, 175, 255)),
        ("留存与原始性", ">=30 日 + SHA-256", (245, 185, 105, 255)),
    ]
    for i, (title, sub, border) in enumerate(rows):
        ry = 285 + i * 125
        d.rounded_rectangle([1126, ry, 1468, ry + 98], radius=10,
                            fill=(30, 56, 90, 235), outline=border, width=2)
        d.text((1144, ry + 16), title, font=font(17, True), fill=(225, 240, 252, 255))
        d.text((1144, ry + 52), sub, font=font(14), fill=(160, 208, 238, 255))
        if i < 3:
            glow_line(d, [(1297, ry + 100), (1297, ry + 123)], (110, 205, 255, 255), 3, 10)

    # ---- 底部合规红线 ----
    d.rounded_rectangle([48, 856, 1488, 936], radius=10,
                        fill=(92, 30, 34, 215), outline=(240, 120, 100, 255), width=2)
    d.text((70, 872), "合规红线：国务院令第 799 号第八条禁装区（含窃听隐私）｜ 第十三条显著提示标识 ｜ 第十七条保存 >=30 日",
           font=font(17, True), fill=(255, 205, 190, 255))
    d.text((70, 904), "《民法典》第 1023 条声音权益；《个人信息保护法》第 26/28/29 条：声纹按敏感个人信息对待，需单独同意",
           font=font(14), fill=(245, 215, 205, 255))

    # ---- 页脚 ----
    d.text((52, 962), "依据：GA/T 1758-2020 · GB 50395-2007 · GB/T 28181-2022 · GA/T 882-2014 · 国务院令第 799 号",
           font=font(14), fill=(150, 195, 228, 255))
    d.text((W - 210, 962), "示意图·非实物", font=font(14, True), fill=(180, 220, 248, 255))

    out = os.path.join(OUT, "cover.png")
    base.convert("RGB").save(out, "PNG")
    print("saved:", out)


if __name__ == "__main__":
    main()
