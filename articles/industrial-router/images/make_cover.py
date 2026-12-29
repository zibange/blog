# -*- coding: utf-8 -*-
"""工业路由器产品综述 —— 封面图（程序化生成，无 AI 位图 / 无水印）

构图（1536 x 1024）：
  - 深蓝渐变背景 + 网格底纹（工业现场与广域无线的空间感）；
  - 左侧现场侧：PLC 控制柜、RS-485 仪表、摄像机、宽压电源与备电；
  - 中部导轨式工业路由器：双 SIM / 5G+4G 链路、IPsec/WireGuard 加密、
    串口与以太网接入、宽压宽温金属壳；顶部两根外接天线与射频波纹；
  - 右侧广域侧：运营商基站与 CGNAT、中心网关/云平台、绿色加密回传光带、
    红色虚线「禁止公网入站管理」边界；
  - 顶部深色半透明圆角底衬 + 白字标题；底部标准条与「示意图·非实物」标注。

Python 教学要点：
  - PIL 的 ImageDraw.rounded_rectangle 画圆角矩形与半透明底衬；
  - 逐行填充实现垂直渐变（O(H) 而非 O(W*H)，效率更高）；
  - Image.alpha_composite 将 RGBA 半透明图层叠回 RGB 底图；
  - font(size, bold) 用字典缓存已加载字体，避免循环里重复读 TTC 文件；
  - zip(items, ys) 把数据列表与纵坐标配对，循环排版更不容易错位；
  - 用 helpers（card / glow_line / node）把重复绘图逻辑封装成函数。
"""
import os
import math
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


def card(d, x0, y0, x1, y1, title, sub, border, bg=(24, 46, 78, 225),
         ts=17, ss=13, title_col=(220, 238, 252, 255)):
    """封装「圆角卡片 + 标题 + 副标题」，统一边距与配色。"""
    d.rounded_rectangle([x0, y0, x1, y1], radius=8, fill=bg, outline=border, width=2)
    d.text((x0 + 14, y0 + 10), title, font=font(ts, True), fill=title_col)
    d.text((x0 + 14, y0 + 42), sub, font=font(ss), fill=(158, 204, 236, 255))


def draw_scene(img):
    """绘制主体场景：现场设备 -> 工业路由器 -> 蜂窝网与中心网关。"""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    # ---- 左侧：现场接入侧 ----
    d.rounded_rectangle([42, 232, 390, 852], radius=14,
                        fill=(20, 48, 82, 225), outline=(120, 170, 210, 190), width=3)
    d.text((66, 250), "现场接入侧（恶劣环境）", font=font(22, True), fill=(215, 235, 250, 255))
    d.text((66, 284), "分散点位无专线，环境宽温宽压", font=font(14), fill=(150, 205, 235, 255))
    left_items = [
        ("PLC 控制柜 / 仪表", "GE · RS-232/485 · DI/DO", (110, 185, 225, 190)),
        ("摄像机 / 传感器", "遥测 · 告警 · 事件抓拍", (110, 185, 225, 190)),
        ("DC 9~36 V 宽压 + 备电", "隔离 · 反接 · 峰值电流核算", (240, 175, 95, 210)),
        ("-40~+75 °C / IP65", "浪涌 4 kV · 等电位接地", (240, 175, 95, 210)),
    ]
    for i, (name, sub, col) in enumerate(left_items):
        y = 320 + i * 126
        bg = (62, 44, 22, 220) if i >= 2 else (30, 68, 108, 225)
        d.rounded_rectangle([66, y, 366, y + 108], radius=8, fill=bg, outline=col, width=2)
        d.text((80, y + 12), name, font=font(17, True), fill=(255, 220, 175, 255) if i >= 2 else (200, 235, 255, 255))
        d.text((80, y + 50), sub, font=font(13), fill=(230, 190, 145, 255) if i >= 2 else (155, 205, 235, 255))

    # ---- 中部：工业路由器本体 ----
    d.rounded_rectangle([428, 232, 1052, 852], radius=14,
                        fill=(30, 32, 72, 232), outline=(160, 130, 240, 215), width=3)
    d.text((454, 250), "工业路由器（广域回传出口）", font=font(23, True), fill=(225, 215, 255, 255))
    d.text((454, 284), "导轨 / 壁挂 · 无风扇金属壳 · 主动发起加密隧道", font=font(14), fill=(180, 165, 235, 255))

    # 顶部两根外接天线 + 射频波纹（放在中框内标题下方的空白带，不与卡片冲突）
    for ax, col in [(872, (90, 215, 165, 255)), (968, (240, 175, 95, 255))]:
        d.line([(ax, 392), (ax, 338)], fill=(190, 210, 235, 255), width=5)
        d.ellipse([ax - 5, 332, ax + 5, 342], fill=col)
        for r in (18, 32, 46):
            d.arc([ax - r, 338 - r, ax + r, 338 + r], start=205, end=335, fill=col, width=2)

    seg_items = [
        ("1  现场接入与协议转换", "串口透传 · VLAN · QoS 分队列", (95, 175, 245, 255)),
        ("2  路由与安全引擎", "NAT · 防火墙 · IPsec / WireGuard", (180, 140, 245, 255)),
        ("3  双 SIM / 多链路管理", "5G / 4G / 有线 WAN · failover 切换", (240, 175, 95, 255)),
        ("4  心跳 · 看门狗 · 双分区 OTA", "断网缓存补发 · 零接触纳管", (90, 215, 165, 255)),
    ]
    for i, (name, sub, col) in enumerate(seg_items):
        y = 408 + i * 84
        d.rounded_rectangle([454, y, 1026, y + 70], radius=8,
                            fill=(22, 26, 58, 230), outline=col, width=2)
        d.text((470, y + 8), name, font=font(16, True), fill=col)
        d.text((470, y + 38), sub, font=font(13), fill=(185, 200, 225, 255))
    # 中部底部红线口径条（顶 762，与最后一段底 750 留 12 px，底 826 < 852）
    d.rounded_rectangle([454, 762, 1026, 826], radius=8,
                        fill=(62, 42, 20, 225), outline=(245, 160, 80, 220), width=2)
    d.text((470, 772), "50 Mbps 标称上行  !=  10.9 Mbps 小包 VPN 有效业务",
           font=font(14, True), fill=(255, 215, 160, 255))
    d.text((470, 798), "双 SIM 切换 20~28 s：保不断联，不保不中断",
           font=font(12), fill=(255, 185, 155, 255))

    # ---- 右侧：广域与中心侧 ----
    d.rounded_rectangle([1090, 232, 1494, 852], radius=14,
                        fill=(20, 48, 82, 225), outline=(120, 170, 210, 190), width=3)
    d.text((1114, 250), "广域回传与中心侧", font=font(22, True), fill=(215, 235, 250, 255))
    d.text((1114, 284), "覆盖、上行与边界合规三账分开算", font=font(14), fill=(150, 205, 235, 255))
    right_items = [
        ("运营商蜂窝网 + APN", "4G Cat.4 / 5G NR · CGNAT", (110, 185, 225, 190)),
        ("中心网关 / 云平台", "主动发起 VPN · 证书双向认证", (90, 215, 165, 220)),
        ("安全与准入边界", "GB/T 42126.4 · CMIIT ID · 进网许可", (180, 140, 245, 220)),
        ("禁止公网入站管理", "关 WAN 管理口 · 白名单 + 审计", (240, 120, 100, 230)),
    ]
    for i, (name, sub, col) in enumerate(right_items):
        y = 320 + i * 126
        bg = (72, 30, 30, 220) if i == 3 else (30, 68, 108, 225)
        d.rounded_rectangle([1114, y, 1470, y + 108], radius=8, fill=bg, outline=col, width=2)
        d.text((1128, y + 12), name, font=font(17, True),
               fill=(255, 205, 190, 255) if i == 3 else (200, 235, 255, 255))
        d.text((1128, y + 50), sub, font=font(13),
               fill=(255, 175, 160, 255) if i == 3 else (155, 205, 235, 255))

    # ---- 连接光带（走三列之间的自由通道，不穿框）----
    glow_line(d, [(390, 440), (428, 440)], (95, 175, 245, 255), width=4, glow=12)
    glow_line(d, [(390, 566), (428, 566)], (95, 175, 245, 255), width=4, glow=12)
    glow_line(d, [(1052, 440), (1090, 440)], (90, 215, 165, 255), width=4, glow=12)
    glow_line(d, [(1052, 566), (1090, 566)], (90, 215, 165, 255), width=4, glow=12)
    # 红色虚线：禁止公网入站管理（走顶部通道 y=352，避免穿右侧框）
    d.line([(1090, 352), (1052, 352)], fill=(240, 120, 100, 255), width=3)
    d.text((1052, 322), "禁入站", font=font(11, True), fill=(255, 165, 150, 255))
    # 光带节点
    node(d, 409, 440, 5, (150, 220, 255, 255))
    node(d, 1071, 440, 5, (120, 240, 190, 255))
    node(d, 1071, 566, 5, (120, 240, 190, 255))

    img = Image.alpha_composite(img.convert("RGBA"), layer)
    return img


def draw_title_and_footer(img):
    """叠加顶部标题底衬与底部标准条；留出独立留白带避免与主体框压字。"""
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([42, 34, 1494, 178], radius=16,
                        fill=(6, 16, 34, 205), outline=(90, 150, 205, 160), width=2)
    d.text((72, 52), "工业路由器产品综述", font=font(46, True), fill=(255, 255, 255, 255))
    d.text((74, 120), "宽温宽压 · 冗余蜂窝回传 · VPN 加密边界 · 面向工程端",
           font=font(19), fill=(175, 220, 250, 255))

    d.rounded_rectangle([42, 878, 1494, 928], radius=10,
                        fill=(8, 22, 42, 200), outline=(80, 135, 185, 150), width=1)
    d.text((66, 890), "依据：GB/T 42126.1/.4 · GB/T 22239 · GB/T 22451 · GB/T 17626 · SRRC 型号核准与进网许可",
           font=font(15), fill=(180, 215, 240, 255))
    d.text((1230, 944), "示意图 · 非实物", font=font(14, True), fill=(150, 185, 215, 255))
    return img


if __name__ == "__main__":
    img = gradient_bg()
    img = draw_scene(img)
    img = draw_title_and_footer(img)
    path = os.path.join(OUT, "cover.png")
    img.convert("RGB").save(path, optimize=True)
    print("saved:", path)
