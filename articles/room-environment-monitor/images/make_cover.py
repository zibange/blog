# -*- coding: utf-8 -*-
"""机房动力环境监控主机产品综述 —— 封面图（程序化生成，无 AI 位图/无水印）

构图（1536 x 1024）：
  - 深蓝渐变背景 + 网格底纹（机房/数据流空间感）；
  - 左侧现场信号区：市电/UPS/电池、精密空调、漏水与温湿度、门禁与火警干接点；
  - 中部动环监控主机（SU）：电源防雷 -> 调理隔离 -> 协议归一 -> 判定收敛 -> 缓存补发 -> 上行联动六段，
    下方列 10 s / ±1 °C / MTBF >=100 000 h 关键数字；
  - 右侧监控中心与分级告警出口，橙红虚线标出「火警强切归消防、空调自控留本机」不越界边界；
  - 绿色采集光带与橙色告警光带连接三区；底部标准条；顶部深色半透明圆角底衬 + 白字标题。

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

# 字体缓存：key=(size, bold)，value=ImageFont 对象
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
    for x in range(0, W, 64):
        d.line([(x, 0), (x, H)], fill=(255, 255, 255, 10), width=1)
    for y in range(0, H, 64):
        d.line([(0, y), (0 + W, y)], fill=(255, 255, 255, 10), width=1)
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
    """绘制主体场景：现场信号 -> 动环监控主机 -> 监控中心与告警出口。"""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    # ---- 左侧：机房现场 ----
    d.rounded_rectangle([42, 246, 392, 842], radius=14,
                        fill=(20, 48, 82, 225), outline=(120, 170, 210, 190), width=3)
    d.text((66, 266), "机房现场信号", font=font(23, True), fill=(215, 235, 250, 255))
    d.text((66, 300), "DI / DO / AI / 智能设备协议", font=font(14), fill=(150, 205, 235, 255))
    left_items = [
        ("市电 / 配电 / UPS", "双路进线 + 电流电压 + 整流状态"),
        ("蓄电池 108 节", "2V 单体巡检 / 误差 <=5 mV"),
        ("精密空调 / 冷水", "温湿度 / 水阀 / 风机 / 能耗"),
        ("漏水绳 / 温湿度", "88 m 定位绳 / 冷通道测点"),
        ("门禁 / 入侵 / 火警", "干接点与 E 接口（火警只读）"),
    ]
    for i, (name, sub) in enumerate(left_items):
        y = 340 + i * 94
        d.rounded_rectangle([66, y, 368, y + 78], radius=8,
                            fill=(30, 68, 108, 225), outline=(110, 185, 225, 190), width=2)
        d.text((80, y + 8), name, font=font(17, True), fill=(200, 235, 255, 255))
        d.text((80, y + 42), sub, font=font(13), fill=(155, 205, 235, 255))

    # ---- 中部：动环监控主机（SU）----
    d.rounded_rectangle([432, 246, 1048, 842], radius=14,
                        fill=(30, 32, 72, 232), outline=(160, 130, 240, 215), width=3)
    d.text((458, 266), "动环监控主机（SU）", font=font(24, True),
           fill=(225, 215, 255, 255))
    d.text((458, 300), "YD/T 1363 五级体系中的现场汇聚节点", font=font(14),
           fill=(180, 165, 235, 255))
    seg_items = [
        ("1  电源与防雷", "双路 UPS 供电  |  电源口 5 kA / 通信口 2 kA", (235, 130, 90, 255)),
        ("2  调理与隔离", "光耦 DI / 隔离 AI / 量程分档  |  2.5 kV 隔离", (240, 175, 95, 255)),
        ("3  采集与协议", "YD/T 1363.3 归一  |  DI 中断上送 + AI 周期轮询", (95, 175, 245, 255)),
        ("4  判定与收敛", "门限去抖 / 四级告警 / 根因树 180 -> 6 条", (180, 140, 245, 255)),
        ("5  存储与补发", "本地环形库  |  断网 4 h 缓存 1.92 MB + 主动补发", (180, 140, 245, 255)),
        ("6  上行与联动", "B 接口 <=10 s 上送  |  遥控白名单 + 容错拦截", (80, 215, 165, 255)),
    ]
    for i, (name, sub, col) in enumerate(seg_items):
        y = 340 + i * 72
        d.rounded_rectangle([458, y, 1022, y + 60], radius=8,
                            fill=(22, 26, 58, 230), outline=col, width=2)
        d.text((474, y + 6), name, font=font(16, True), fill=col)
        d.text((474, y + 34), sub, font=font(13), fill=(185, 200, 225, 255))
    d.text((458, 792), "MTBF(SM/SU) >=100 000 h  |  温度 ±1 °C  |  湿度 <=5%RH",
           font=font(14, True), fill=(150, 230, 200, 255))

    # ---- 右侧：监控中心与告警出口 ----
    d.rounded_rectangle([1088, 246, 1494, 842], radius=14,
                        fill=(18, 52, 74, 230), outline=(95, 220, 175, 210), width=3)
    d.text((1112, 266), "监控中心与告警出口", font=font(22, True),
           fill=(200, 255, 225, 255))
    d.text((1112, 300), "10 s 内反应到上一级监控中心", font=font(14),
           fill=(150, 225, 195, 255))
    right_items = [
        ("SS / LSC / SC 平台", "拓扑显示 / 报表 / 校时 / 审计"),
        ("分级外呼与派单", "短信 / 电话 / APP / 工单闭环"),
        ("原始事件全量留存", "收敛只作用于通知与工单层"),
    ]
    for i, (name, sub) in enumerate(right_items):
        y = 340 + i * 104
        d.rounded_rectangle([1112, y, 1470, y + 88], radius=8,
                            fill=(26, 68, 88, 225), outline=(110, 220, 185, 190), width=2)
        d.text((1128, y + 10), name, font=font(17, True), fill=(200, 245, 230, 255))
        d.text((1128, y + 48), sub, font=font(13), fill=(155, 215, 205, 255))
    # 不越界边界框（与上方卡片间距 20 px，不与光带重叠）
    d.rounded_rectangle([1112, 668, 1470, 820], radius=8,
                        fill=(72, 32, 32, 225), outline=(240, 120, 100, 220), width=2)
    d.text((1128, 682), "不越界边界", font=font(17, True), fill=(255, 200, 185, 255))
    d.text((1128, 718), "火警强切归消防联动控制器", font=font(14), fill=(240, 215, 210, 255))
    d.text((1128, 748), "空调 / UPS 自控留在本机", font=font(14), fill=(240, 215, 210, 255))
    d.text((1128, 778), "DO 仅白名单 + 错误命令拒绝", font=font(14), fill=(240, 215, 210, 255))

    # ---- 光带（走三区之间的空白通道，不穿框）----
    glow_line(d, [(392, 430), (412, 430), (412, 520), (432, 520)], (90, 225, 175, 255))
    glow_line(d, [(392, 560), (412, 560), (412, 660), (432, 660)], (90, 225, 175, 255))
    glow_line(d, [(1048, 420), (1068, 420), (1068, 390), (1088, 390)], (245, 160, 80, 255))
    glow_line(d, [(1048, 620), (1068, 620), (1068, 580), (1088, 580)], (245, 160, 80, 255))
    for cx, cy, col in [(412, 520, (90, 225, 175, 255)),
                        (412, 660, (90, 225, 175, 255)),
                        (1068, 390, (245, 160, 80, 255)),
                        (1068, 580, (245, 160, 80, 255))]:
        node(d, cx, cy, 5, col)

    return Image.alpha_composite(img.convert("RGBA"), layer)


def draw_title_and_footer(img):
    """顶部标题底衬与底部标准条：保证白字与深底对比度。"""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    # 标题底衬（不压主场景顶边 246）
    d.rounded_rectangle([42, 34, 1494, 194], radius=18,
                        fill=(6, 16, 34, 210), outline=(120, 185, 230, 150), width=2)
    d.text((76, 58), "机房动力环境监控主机产品综述", font=font(42, True),
           fill=(255, 255, 255, 255))
    d.text((78, 126), "市电 / 配电 / 漏水 / 温湿度 / 安防 -> 统一告警出口  |  10 s 闭环 · 协议归一 · 断网补发",
           font=font(19), fill=(175, 220, 250, 255))

    # 底部标准条
    d.rounded_rectangle([42, 872, 1494, 944], radius=12,
                        fill=(42, 28, 16, 220), outline=(235, 150, 80, 190), width=2)
    d.text((68, 892), "YD/T 1363.1-2023  |  GB 50174-2017 11.2  |  GB 50462-2024 第10章  |  GB/T 51409-2020",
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
