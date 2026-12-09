"""產生 App 圖示 AppIcon.icns（只在想換圖示時才需要重跑）。
用法：packaging/.build-venv/bin/python packaging/make_icon.py

來源圖是 packaging/logo-source.png（橫式 logo：左邊橢圓貓標、右邊文字）。
圖示是正方形，橫式整張放進去會太小，所以只取左邊的橢圓貓標，放在白色圓角方形上。
"""
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
S = 1024


def crop_mark(src: Image.Image) -> Image.Image:
    """從橫式 logo 裁出左邊的橢圓貓標。"""
    rgb = src.convert("RGB")
    w, h = rgb.size
    px = rgb.load()
    ink = [sum(1 for y in range(h) if min(px[x, y]) < 200) for x in range(w)]
    # 橢圓與右邊文字塊之間墨色最少的那一欄，就是分界
    lo, hi = int(w * 0.22), int(w * 0.40)
    split = min(range(lo, hi), key=lambda x: ink[x])
    left = rgb.crop((0, 0, split, h))
    lp = left.load()
    # 尾巴尖端緊貼右邊的綠色文字塊：把混進來的綠色邊緣塗白，才不會留下雜點
    for x in range(left.width):
        for y in range(h):
            r, g, b = lp[x, y]
            if g > r + 25 and b > r + 10:
                lp[x, y] = (255, 255, 255)
    xs = [x for x in range(left.width) for y in range(h) if min(lp[x, y]) < 200]
    ys = [y for x in range(left.width) for y in range(h) if min(lp[x, y]) < 200]
    return left.crop((min(xs), min(ys), max(xs) + 1, max(ys) + 1))


def draw() -> Image.Image:
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    m = 100                     # macOS 圖示四周留白約 10%
    d.rounded_rectangle([m, m, S - m, S - m], radius=185, fill=(255, 255, 255, 255),
                        outline=(225, 227, 230, 255), width=4)
    mark = crop_mark(Image.open(HERE / "logo-source.png"))
    target_w = int((S - 2 * m) * 0.84)
    target_h = int(mark.height * target_w / mark.width)
    mark = mark.resize((target_w, target_h), Image.LANCZOS).convert("RGBA")
    img.paste(mark, ((S - target_w) // 2, (S - target_h) // 2))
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
