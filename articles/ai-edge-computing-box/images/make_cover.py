# -*- coding: utf-8 -*-
"""AI 边缘计算终端产品综述 —— 封面图（程序化生成，无 AI 位图/无水印）

构图：深蓝渐变背景 + 左侧分布式摄像机群（多路视频流）
      + 中部边缘计算盒（NPU 算力档位 + 五段流水线 + 解码/检测/跟踪/属性）
      + 绿色细光带把「事件+抓拍」送到右上中心平台
      + 红色虚线表示「原始视频不出域、按需才调取」
      + 下方云端算法算力平台向边缘下发算法包。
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


def glow_line(draw, pts, color, width=5, glow=20, dash=False):
    """带辉光的折线：先画粗的半透明辉光层，再画亮的细线。"""
    draw.line(pts, fill=tuple(int(c * 0.35) for c in color), width=glow, joint="curve")
    if dash:
        # 简易虚线：沿折线按段画短划线
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            dx, dy = x2 - x1, y2 - y1
            steps = max(1, int(((dx * dx + dy * dy) ** 0.5) / 22))
            for i in range(steps):
                if i % 2 == 0:
                    t1, t2 = i / steps, (i + 0.6) / steps
                    draw.line([(x1 + dx * t1, y1 + dy * t1),
                               (x1 + dx * t2, y1 + dy * t2)], fill=color, width=width)
    else:
        draw.line(pts, fill=color, width=width, joint="curve")


def node(draw, cx, cy, r, color=(120, 200, 240, 255)):
    """画一个数据节点光点：外圈柔光 + 内芯亮点。"""
    for rr, a in [(r * 2.2, 30), (r * 1.4, 70), (r, 210)]:
        draw.ellipse([cx - rr, cy - rr, cx + rr, cy + rr],
                     fill=(color[0], color[1], color[2], a))


def draw_scene(img):
    """在底图上画主体场景：摄像机群 + 边缘盒 + 中心平台 + 算法平台。"""
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    # ---- 左侧：分布式摄像机群 ----
    d.rounded_rectangle([45, 330, 360, 880], radius=14,
                        fill=(20, 48, 82, 220), outline=(120, 170, 210, 180), width=3)
    d.text((70, 352), "前端采集（利旧）", font=font(24, True), fill=(215, 235, 250, 255))
    cam_y = [420, 530, 640, 750]
    for i, cy in enumerate(cam_y):
        d.rounded_rectangle([80, cy, 200, cy + 58], radius=8,
                            fill=(32, 66, 104, 240), outline=(120, 200, 245, 220), width=2)
        d.rectangle([200, cy + 14, 250, cy + 30], fill=(90, 150, 200, 240))
        d.text((88, cy + 16), "IPC %d" % (i + 1), font=font(18), fill=(180, 220, 250, 255))
        node(d, 258, cy + 22, 7, (120, 200, 245, 255))
    d.text((80, 835), "4MP / RTSP / GB28181", font=font(17), fill=(150, 200, 240, 255))

    # ---- 中部：边缘计算盒 ----
    box_x0, box_y0, box_x1, box_y1 = 430, 340, 900, 860
    d.rounded_rectangle([box_x0, box_y0, box_x1, box_y1], radius=18,
                        fill=(16, 42, 74, 235), outline=(110, 225, 170, 235), width=4)
    d.text((box_x0 + 30, box_y0 + 26), "AI 边缘计算终端", font=font(30, True),
           fill=(150, 255, 200, 255))
    d.text((box_x0 + 30, box_y0 + 72), "算力 16 TOPS INT8  |  有效约 8 TOPS",
           font=font(19), fill=(180, 230, 205, 255))

    # 五段流水线（框内一行五格）
    stages = ["解码", "预处理", "检测", "跟踪", "属性"]
    sx0 = box_x0 + 30
    stage_y = box_y0 + 130
    sw, sgap = 78, 14
    for i, s in enumerate(stages):
        x = sx0 + i * (sw + sgap)
        d.rounded_rectangle([x, stage_y, x + sw, stage_y + 52], radius=8,
                            fill=(30, 70, 105, 240), outline=(120, 200, 245, 220), width=2)
        d.text((x + 14, stage_y + 14), s, font=font(19, True), fill=(200, 235, 255, 255))
        if i < len(stages) - 1:
            d.line([(x + sw + 1, stage_y + 26), (x + sw + sgap - 1, stage_y + 26)],
                   fill=(160, 200, 230, 200), width=3)

    # 事件封装 + 本地缓存
    d.rounded_rectangle([box_x0 + 30, box_y0 + 220, box_x1 - 30, box_y0 + 292], radius=10,
                        fill=(24, 60, 48, 235), outline=(110, 225, 170, 220), width=2)
    d.text((box_x0 + 48, box_y0 + 238), "事件封装 + 本地缓存", font=font(21, True),
           fill=(170, 250, 205, 255))
    d.text((box_x0 + 48, box_y0 + 268), "GB28181 / GA-T 1400 上报", font=font(18),
           fill=(150, 220, 185, 255))

    # 算力路数对比条（框内）
    d.text((box_x0 + 30, box_y0 + 330), "可带路数（算例1）", font=font(19, True),
           fill=(255, 205, 150, 255))
    d.text((box_x0 + 30, box_y0 + 362), "单算法满帧 8 路 / 三算法约 2.7 路",
           font=font(17), fill=(255, 220, 180, 255))
    d.text((box_x0 + 30, box_y0 + 392), "检测率>=95% / 结果<=1s（GB/T 30147）",
           font=font(17), fill=(200, 230, 205, 255))
    d.text((box_x0 + 30, box_y0 + 430), "省带宽 98.9%，但算力总量并未减少（算例2/3）",
           font=font(17), fill=(180, 220, 245, 255))

    # 视频流进盒（摄像机 -> 盒）
    for cy in cam_y:
        glow_line(d, [(258, cy + 22), (400, cy + 22), (400, box_y0 + 156), (box_x0, box_y0 + 156)],
                  (120, 190, 240, 235), width=3, glow=10)

    # ---- 右上：中心平台 ----
    d.rounded_rectangle([1080, 330, 1500, 560], radius=14,
                        fill=(16, 40, 70, 235), outline=(130, 180, 220, 220), width=4)
    d.text((1105, 352), "中心平台（VMS / 视图库）", font=font(24, True),
           fill=(210, 235, 252, 255))
    d.text((1105, 400), "事件 + 抓拍入库", font=font(20), fill=(180, 220, 250, 255))
    d.text((1105, 436), "342 kbps（原 32 Mbps）", font=font(18), fill=(150, 235, 195, 255))
    d.text((1105, 472), "告警联动 / 检索 / 归档", font=font(18), fill=(150, 200, 240, 255))
    node(d, 1290, 520, 9, (110, 225, 170, 255))

    # 绿色细光带：边缘 -> 中心（事件回传）
    glow_line(d, [(box_x1, box_y0 + 250), (1010, box_y0 + 250), (1010, 470), (1080, 470)],
              (80, 220, 150, 255), width=4, glow=14)
    d.text((1000, 585), "事件元数据回传（省带宽）", font=font(18), fill=(150, 235, 195, 255))

    # 红色虚线：原始视频不出域
    glow_line(d, [(box_x1, box_y0 + 300), (990, box_y0 + 300), (990, 640), (1080, 640)],
              (255, 100, 90, 235), width=3, glow=12, dash=True)
    d.rounded_rectangle([930, 660, 1500, 720], radius=12,
                        fill=(70, 30, 30, 220), outline=(255, 120, 110, 230), width=3)
    d.text((950, 676), "原始视频不出域：人脸/车牌留本地，视频按需调取",
           font=font(18, True), fill=(255, 180, 165, 255))

    # ---- 下方：算法算力平台下发算法包 ----
    d.rounded_rectangle([430, 890, 900, 975], radius=12,
                        fill=(45, 30, 70, 230), outline=(160, 130, 235, 230), width=3)
    d.text((450, 906), "云端算法算力平台：算法包 / 任务 / 模型版本下发",
           font=font(19), fill=(205, 185, 250, 255))
    d.text((450, 938), "容器化加载 / OTA / 节点保活（T/BAX 0006.3-2025）",
           font=font(16), fill=(175, 160, 220, 255))
    glow_line(d, [(665, 890), (665, box_y1 + 8)], (160, 120, 235, 255), width=3, glow=12, dash=True)

    # 右下角标注
    # 修复：原 y=900~965 与「示意图·非实物」标签(y=940~990)重叠压字；
    # 上移到 y=790~868，与上方红色虚线框(y<=720)和标签(y>=940)均留出间隙。
    d.rounded_rectangle([1160, 790, 1500, 872], radius=12,
                        fill=(6, 18, 38, 170))
    d.text((1180, 804), "省带宽 / 省中心算力 / 数据不出域", font=font(19, True),
           fill=(200, 255, 220, 255))
    d.text((1180, 836), "算力是空间重排，不是凭空变多", font=font(16),
           fill=(160, 210, 235, 255))

    img.paste(Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB"))
    return img


def add_title(img):
    """叠加标题与副标题：深色半透明圆角底衬 + 白字，保证对比度。"""
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    d.rounded_rectangle([70, 55, 1330, 235], radius=28, fill=(6, 18, 38, 200))
    d.text((108, 88), "AI 边缘计算终端", font=font(62, True),
           fill=(255, 255, 255, 255))
    d.line([(110, 182), (1230, 182)], fill=(120, 200, 240, 180), width=4)
    d.text((110, 196), "靠近摄像机做结构化推理，只回传结果 —— 省带宽也省算力",
           font=font(24), fill=(180, 220, 245, 255))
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
