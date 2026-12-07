#!/usr/bin/env python3
"""把 desktop/bundle.html 转成 C 字节数组头 desktop/bundle_html.h，供壳程序内嵌。"""
import os

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO, "desktop", "bundle.html")
OUT = os.path.join(REPO, "desktop", "bundle_html.h")


def main():
    with open(SRC, "rb") as f:
        data = f.read()
    lines = []
    lines.append("// 自动生成，勿手改。由 tools/emit_header.py 从 desktop/bundle.html 生成。")
    lines.append("#pragma once")
    lines.append("#include <stddef.h>")
    lines.append("static const unsigned char bundle_html[] = {")
    for i in range(0, len(data), 20):
        chunk = data[i:i + 20]
        lines.append(",".join(str(b) for b in chunk) + ",")
    lines.append("};")
    lines.append("static const size_t bundle_html_len = %d;" % len(data))
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("bundle_html.h bytes=%d (raw html=%d)" % (os.path.getsize(OUT), len(data)))


if __name__ == "__main__":
    main()
