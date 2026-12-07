#!/usr/bin/env python3
"""
把纯前端 catch-the-cat 打包成“自包含单 HTML”，供桌面壳内嵌加载。

桌面 WebView2 用 NavigateToString 加载（origin 为 about:blank，无 base 路径），
因此必须把 assets 里的 JS 全部内联，去掉 manifest / preload / service worker 等
依赖外部文件或 http(s) 环境的引用。

输出: desktop/bundle.html
"""
import os
import re

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_HTML = os.path.join(REPO, "index.html")
OUT = os.path.join(REPO, "desktop", "bundle.html")


def inline_script(rel_path):
    with open(os.path.join(REPO, rel_path), encoding="utf-8") as f:
        code = f.read()
    # 防止内联脚本里的 </script> 提前闭合标签（\/ 在 JS 字符串里等价于 /）
    code = code.replace("</script", "<\\/script")
    return "<script>\n" + code + "\n</script>"


def main():
    with open(SRC_HTML, encoding="utf-8") as f:
        html = f.read()

    # 去掉 manifest / preload（桌面不需要，且会请求外部文件）
    html = re.sub(r'<link rel="manifest"[^>]*>\s*', "", html)
    html = re.sub(r'<link rel="preload"[^>]*>\s*', "", html)

    # 三个外部脚本内联
    for name in ["phaser.min.js", "catch-the-cat.js", "layout.js"]:
        tag = '<script src="assets/%s"></script>' % name
        if tag not in html:
            raise SystemExit("未找到待内联脚本标签: " + tag)
        html = html.replace(tag, inline_script("assets/" + name), 1)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(html)

    # 校验：不应再残留外部 src 引用
    leftover = re.findall(r'<script[^>]+src=', html)
    print("bundle.html bytes=%d, leftover external <script src>=%d" % (len(html.encode("utf-8")), len(leftover)))


if __name__ == "__main__":
    main()
