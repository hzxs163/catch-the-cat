#!/usr/bin/env python3
"""
生成安卓启动图标，使用原版「黑猫」美术（assets/icon-512.png：#B3D9FF 浅蓝底 + 黑猫）。

产物：
1. 各密度位图 ic_launcher.png / ic_launcher_round.png —— 直接用原黑猫图缩放
   （兼容 Android 7/8，即 API 24/25，不支持自适应图标的设备）。
2. drawable-nodpi/ic_launcher_foreground.png —— 把原图浅蓝底抠成透明的黑猫前景，
   供自适应图标 (mipmap-anydpi-v26) 使用，背景层用同样的 #B3D9FF，
   最终在设备上呈现≈原版黑猫效果。

自适应图标的 XML 与背景色已随仓库提交；本脚本只生成位图与前景，构建前在 CI 运行，
生成物不纳入版本库（见 .gitignore）。
"""
import os
import sys

try:
    from PIL import Image, ImageDraw
except ImportError:
    sys.exit("需要 Pillow：pip install Pillow")

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO, "assets", "icon-512.png")
RES = os.path.join(REPO, "android", "app", "src", "main", "res")
BG = (179, 217, 255)  # #B3D9FF，原版浅蓝底

SIZES = {
    "mipmap-mdpi": 48,
    "mipmap-hdpi": 72,
    "mipmap-xhdpi": 96,
    "mipmap-xxhdpi": 144,
    "mipmap-xxxhdpi": 192,
}

# 自适应前景画布 432，猫占安全区约 66%
FG_CANVAS = 432
FG_SCALE = 0.66


def src():
    return Image.open(SRC).convert("RGBA")


def legacy_square(size):
    # 原版黑猫图，等比缩放（自带蓝底）
    return src().resize((size, size), Image.LANCZOS)


def legacy_round(size):
    img = src().resize((size * 4, size * 4), Image.LANCZOS)
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).ellipse((0, 0, img.size[0], img.size[1]), fill=255)
    img.putalpha(mask)
    return img.resize((size, size), Image.LANCZOS)


def foreground():
    # 把浅蓝底抠成透明，保留黑猫
    im = src()
    px = im.load()
    w, h = im.size
    thr2 = 60 * 60  # 与背景色的距离阈值
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if (r - BG[0]) ** 2 + (g - BG[1]) ** 2 + (b - BG[2]) ** 2 < thr2:
                px[x, y] = (r, g, b, 0)
    # 缩放到前景画布安全区
    content = int(FG_CANVAS * FG_SCALE)
    cat = im.resize((content, content), Image.LANCZOS)
    canvas = Image.new("RGBA", (FG_CANVAS, FG_CANVAS), (0, 0, 0, 0))
    off = (FG_CANVAS - content) // 2
    canvas.alpha_composite(cat, (off, off))
    return canvas


def main():
    if not os.path.exists(SRC):
        sys.exit("找不到源图标: " + SRC)
    made = 0
    for folder, size in SIZES.items():
        out = os.path.join(RES, folder)
        os.makedirs(out, exist_ok=True)
        legacy_square(size).save(os.path.join(out, "ic_launcher.png"))
        legacy_round(size).save(os.path.join(out, "ic_launcher_round.png"))
        made += 2
    dnr = os.path.join(RES, "drawable-nodpi")
    os.makedirs(dnr, exist_ok=True)
    foreground().save(os.path.join(dnr, "ic_launcher_foreground.png"))
    made += 1
    print("生成 %d 个图标文件 -> %s" % (made, RES))


if __name__ == "__main__":
    main()
