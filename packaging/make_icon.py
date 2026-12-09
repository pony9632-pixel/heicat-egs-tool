"""產生 App 圖示 AppIcon.icns（只在想換圖示時才需要重跑）。
用法：packaging/.build-venv/bin/python packaging/make_icon.py
"""
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
S = 1024


def draw() -> Image.Image:
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # macOS 圖示：四周留白約 10%，圓角方形底
    m = 100
    d.rounded_rectangle([m, m, S - m, S - m], radius=185, fill=(34, 34, 38, 255))
    # 黃色紙箱（等角視圖）
    yellow, yellow_side, yellow_top = (247, 201, 40), (222, 172, 20), (255, 224, 110)
    cx, top, mid, bot, w = 512, 300, 440, 760, 250
    d.polygon([(cx, top), (cx + w, top + 110), (cx, mid + 80), (cx - w, top + 110)], fill=yellow_top)
    d.polygon([(cx - w, top + 110), (cx, mid + 80), (cx, bot), (cx - w, bot - 130)], fill=yellow)
    d.polygon([(cx + w, top + 110), (cx, mid + 80), (cx, bot), (cx + w, bot - 130)], fill=yellow_side)
    # 封箱膠帶
    tape = (34, 34, 38, 255)
    d.polygon([(cx - 135, top + 50), (cx - 85, top + 28), (cx + 165, top + 138), (cx + 115, top + 160)], fill=tape)
    d.polygon([(cx + 115, top + 160), (cx + 165, top + 138), (cx + 165, top + 250), (cx + 115, top + 272)], fill=tape)
    return img


def main():
    img = draw()
    with tempfile.TemporaryDirectory() as tmp:
        iconset = Path(tmp) / "AppIcon.iconset"
        iconset.mkdir()
        for size in (16, 32, 128, 256, 512):
            img.resize((size, size), Image.LANCZOS).save(iconset / f"icon_{size}x{size}.png")
            img.resize((size * 2, size * 2), Image.LANCZOS).save(iconset / f"icon_{size}x{size}@2x.png")
        subprocess.run(["iconutil", "-c", "icns", str(iconset), "-o", str(HERE / "AppIcon.icns")], check=True)
    img.save(HERE / "AppIcon.png")
    print("OK:", HERE / "AppIcon.icns")


if __name__ == "__main__":
    main()
