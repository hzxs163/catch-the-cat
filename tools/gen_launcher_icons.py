#!/usr/bin/env python3
"""
生成安卓自适应启动图标的各密度位图（兼容 Android 7/8，即 API 24/25）。

把游戏图标 assets/icon-512.png 合成到主题蓝底 (#B3D9FF) 上（浅色背景需深一点的前景，
这里保留原始猫图标本身），缩放到安全区内，输出各 mipmap 密度的
ic_launcher.png 与 ic_launcher_round.png（圆形裁切）。

自适应矢量图标 (mipmap-anydpi-v26/*.xml) 已随仓库提交；本脚本只补齐位图兜底。
GitHub Actions 构建前会自动运行本脚本，因此生成的 PNG 不纳入版本库（见 .gitignore）。
"""
import os
import sys

try:
    from PIL import Image, ImageOps
except ImportError:
    sys.exit("需要 Pillow：pip install Pillow")

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO, "assets", "icon-512.png")
RES = os.path.join(REPO, "android", "app", "src", "main", "res")
BG = (179, 217, 255, 255)  # #B3D9FF

# 密度 -> 边长(px)
SIZES = {
    "mipmap-mdpi": 48,
    "mipmap-hdpi": 72,
    "mipmap-xhdpi": 96,
    "mipmap-xxhdpi": 144,
    "mipmap-xxxhdpi": 192,
}

# 自适应图标安全区约 66/108，位图兜底用 78% 留白边
PAD = 0.78


def square_icon(size):
    base = Image.new("RGBA", (size, size), BG)
    content = int(size * PAD)
    fg = Image.open(SRC).convert("RGBA").resize((content, content), Image.LANCZOS)
    off = (size - content) // 2
    base.alpha_composite(fg, (off, off))
    return base


def round_icon(size):
    img = square_icon(size).resize((size * 4, size * 4), Image.LANCZOS)
    mask = Image.new("L", img.size, 0)
    from PIL import ImageDraw
    d = ImageDraw.Draw(mask)
    d.ellipse((0, 0, img.size[0], img.size[1]), fill=255)
    img.putalpha(mask)
    return img.resize((size, size), Image.LANCZOS)


def main():
    if not os.path.exists(SRC):
        sys.exit("找不到源图标: " + SRC)
    made = 0
    for folder, size in SIZES.items():
        out = os.path.join(RES, folder)
        os.makedirs(out, exist_ok=True)
        square_icon(size).save(os.path.join(out, "ic_launcher.png"))
        round_icon(size).save(os.path.join(out, "ic_launcher_round.png"))
        made += 2
    print("生成 %d 个启动图标位图 -> %s" % (made, RES))


if __name__ == "__main__":
    main()
