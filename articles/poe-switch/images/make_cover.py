# -*- coding: utf-8 -*-
"""PoE 交换机产品综述 —— 封面图（程序化生成，无 AI 位图 / 无水印）

构图（1536 x 1024）：
  - 深蓝渐变背景 + 网格底纹（弱电机房与数据电力同缆的空间感）；
  - 左侧供电与网络侧：AC 220 V / UPS、SFP 上联与网管、非标被动 PoE 禁区；
  - 中部 PoE 交换机（PSE）：检测 25 kΩ -> 分级 Class 0~8 -> 功率分配（预算池 +
    GuardBand）-> 限流与 MPS -> 交换转发，底部标四档功率口径；
  - 右侧受电侧（PD）：Cat6 23 AWG <=100 m 同缆送数据与 44~57 V，枪机、球机、
    面板 AP、重型球机与小基站；红色虚线标「非标被动 PoE 禁止混接」边界；
  - 顶部深色半透明圆角底衬 + 白字标题；底部标准条。

Python 教学要点：
  - PIL 的 ImageDraw.rounded_rectangle 画圆角矩形与半透明底衬；
  - 逐行填充实现垂直渐变（O(H) 而非 O(W*H)，效率更高）；
  - Image.alpha_composite 将 RGBA 半透明图层叠回 RGB 底图；
  - font(size, bold) 用字典缓存已加载字体，避免循环里重复读 TTC 文件；
  - zip(items, ys) 把数据列表与纵坐标配对，循环排版更不容易错位；
  - 变量命名用英文、注释用中文，便于对照阅读每一步绘图逻辑。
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
    # RGB 底图上不能用带 alpha 的白色（会被当作纯白画成亮网格），改用略亮于底色的深蓝细线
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


def draw_scene(img):
    """绘制主体场景：供电与上联 -> PoE 交换机 PSE -> 受电 PD 终端。"""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    # ---- 左侧：供电侧与网络侧 ----
    d.rounded_rectangle([42, 246, 392, 842], radius=14,
                        fill=(20, 48, 82, 225), outline=(120, 170, 210, 190), width=3)
    d.text((66, 266), "供电侧与网络侧", font=font(23, True), fill=(215, 235, 250, 255))
    d.text((66, 300), "整机电源与上行链路分开核算", font=font(14), fill=(150, 205, 235, 255))
    left_items = [
        ("AC 220 V / UPS", "整机电源 + N+1 冗余", (110, 185, 225, 190)),
        ("SFP 光口 / 千兆上联", "背板线速 · 缓存 · QoS", (110, 185, 225, 190)),
        ("GB 50311 / 50312", "信道 <=100 m · 永久链路认证", (110, 185, 225, 190)),
        ("非标被动 PoE 禁区", "24/48 V 常开，无 25 kOhm 探测", (240, 120, 100, 220)),
    ]
    for i, (name, sub, col) in enumerate(left_items):
        y = 340 + i * 118
        bg = (72, 30, 30, 220) if i == 3 else (30, 68, 108, 225)
        d.rounded_rectangle([66, y, 368, y + 100], radius=8,
                            fill=bg, outline=col, width=2)
        d.text((80, y + 10), name, font=font(17, True), fill=(255, 205, 190, 255) if i == 3 else (200, 235, 255, 255))
        d.text((80, y + 48), sub, font=font(13), fill=(255, 175, 160, 255) if i == 3 else (155, 205, 235, 255))

    # ---- 中部：PoE 交换机（PSE）----
    d.rounded_rectangle([432, 246, 1048, 842], radius=14,
                        fill=(30, 32, 72, 232), outline=(160, 130, 240, 215), width=3)
    d.text((458, 266), "PoE 交换机（PSE 本体）", font=font(24, True),
           fill=(225, 215, 255, 255))
    d.text((458, 300), "单根双绞线同传数据与 44~57 V 直流：先握手再上电", font=font(14),
           fill=(180, 165, 235, 255))
    seg_items = [
        ("1  检测与分级", "2.8~10 V / 25 kOhm 签名  ->  Class 0~8", (180, 140, 245, 255)),
        ("2  功率分配引擎", "整机预算池 + GuardBand + LLDP 动态申报", (240, 175, 95, 255)),
        ("3  限流与 MPS", "拔线 / 短路 / 过流断电  |  Critical / High / Low", (180, 140, 245, 255)),
        ("4  线对驱动", "Mode A/B 两对  |  bt 4PPoE 四对并联", (95, 175, 245, 255)),
        ("5  交换转发引擎", "VLAN · QoS · 缓存 · 背板（与供电独立）", (80, 215, 165, 255)),
    ]
    for i, (name, sub, col) in enumerate(seg_items):
        y = 340 + i * 84
        d.rounded_rectangle([458, y, 1022, y + 70], radius=8,
                            fill=(22, 26, 58, 230), outline=col, width=2)
        d.text((474, y + 8), name, font=font(16, True), fill=col)
        d.text((474, y + 38), sub, font=font(13), fill=(185, 200, 225, 255))
    # 中部底部功率口径条（顶 764，与最后一段底 746 留 18 px，底 824 < 842）
    d.rounded_rectangle([458, 764, 1022, 824], radius=8,
                        fill=(62, 42, 20, 225), outline=(245, 160, 80, 220), width=2)
    d.text((474, 773), "PSE 输出 15.4 / 30 / 60 / 90 W  !=  PD 到手 12.95 / 25.5 / 51 / 71.3 W",
           font=font(14, True), fill=(255, 215, 160, 255))
    d.text((474, 800), "差额为 100 m 信道线损预算；单口档位与整机预算必须分别核对",
           font=font(13), fill=(235, 195, 155, 255))

    # ---- 右侧：受电侧 PD ----
    d.rounded_rectangle([1088, 246, 1494, 842], radius=14,
                        fill=(18, 52, 74, 230), outline=(95, 220, 175, 210), width=3)
    d.text((1112, 266), "受电侧（PD 终端）", font=font(22, True),
           fill=(200, 255, 225, 255))
    d.text((1112, 300), "Cat6 23 AWG 纯铜 · 信道 <=100 m", font=font(14),
           fill=(150, 225, 195, 255))
    right_items = [
        ("枪机 · IP 电话 · 读卡器", "802.3af：PD 12.95 W"),
        ("红外球机 · 面板 AP", "802.3at：PD 25.5 W"),
        ("重型球机 · Wi-Fi 7 AP", "802.3bt T3：PD 51 W"),
        ("加热器球机 · 5G 小基站", "802.3bt T4：PD 71.3 W"),
    ]
    for i, (name, sub) in enumerate(right_items):
        y = 340 + i * 104
        d.rounded_rectangle([1112, y, 1470, y + 88], radius=8,
                            fill=(26, 68, 88, 225), outline=(110, 220, 185, 190), width=2)
        d.text((1128, y + 10), name, font=font(17, True), fill=(200, 245, 230, 255))
        d.text((1128, y + 48), sub, font=font(13), fill=(155, 215, 205, 255))
    # 底部散热提示框（顶 764，与末卡底 740 留 24 px，底 824 < 842）
    d.rounded_rectangle([1112, 764, 1470, 824], radius=8,
                        fill=(70, 36, 24, 225), outline=(245, 150, 90, 210), width=2)
    d.text((1128, 774), "24 根满 bt 成捆 = 桥架内 449 W", font=font(15, True),
           fill=(255, 205, 170, 255))
    d.text((1128, 800), "线束散热与温升降额需一并核算", font=font(13),
           fill=(230, 180, 150, 255))

    # ---- 光带连线：只在列间空隙走，不穿框 ----
    glow_line(d, [(392, 420), (432, 420)], (90, 225, 175, 255), width=4, glow=14)
    glow_line(d, [(392, 538), (432, 538)], (90, 225, 175, 255), width=4, glow=14)
    glow_line(d, [(1048, 420), (1088, 420)], (90, 225, 175, 255), width=4, glow=14)
    glow_line(d, [(1048, 624), (1088, 624)], (90, 225, 175, 255), width=4, glow=14)
    # 非标禁区：红色虚线止于交换机外框前，不进入 PSE
    for x0 in range(396, 428, 12):
        d.line([(x0, 754), (min(x0 + 7, 430), 754)], fill=(245, 110, 95, 235), width=3)
    d.text((396, 770), "禁止混接", font=font(12, True), fill=(255, 160, 145, 255))

    for cx, cy, col in [(412, 420, (90, 225, 175, 255)),
                        (412, 538, (90, 225, 175, 255)),
                        (1068, 420, (90, 225, 175, 255)),
                        (1068, 624, (90, 225, 175, 255))]:
        node(d, cx, cy, 5, col)

    return Image.alpha_composite(img.convert("RGBA"), layer)


def draw_title_and_footer(img):
    """顶部标题底衬与底部标准条：保证白字与深底对比度。"""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    d.rounded_rectangle([42, 34, 1494, 194], radius=18,
                        fill=(6, 16, 34, 210), outline=(120, 185, 230, 150), width=2)
    d.text((76, 58), "PoE 交换机产品综述", font=font(42, True),
           fill=(255, 255, 255, 255))
    d.text((78, 126), "一根网线同时传数据与电力  |  检测 · 分级 · 预算分配 · MPS 维持  |  af / at / bt 四档",
           font=font(19), fill=(175, 220, 250, 255))

    d.rounded_rectangle([42, 872, 1494, 944], radius=12,
                        fill=(42, 28, 16, 220), outline=(235, 150, 80, 190), width=2)
    d.text((68, 892), "IEEE 802.3af (Clause 33)  |  802.3at  |  802.3bt (Clause 145)  |  GB 50311-2016  |  GB/T 50312-2016",
           font=font(18, True), fill=(255, 215, 170, 255))
    d.text((1330, 966), "示意图 · 非实物", font=font(15), fill=(160, 195, 220, 255))

    return Image.alpha_composite(img, layer)


if __name__ == "__main__":
    base = gradient_bg()
    base = draw_scene(base)
    final = draw_title_and_footer(base).convert("RGB")
    path = os.path.join(OUT, "cover.png")
    final.save(path, "PNG")
    print("saved:", path, final.size)
