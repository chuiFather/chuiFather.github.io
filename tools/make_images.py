"""홈에 쓰는 그림 만들기 (Pillow 필요: pip install pillow)

  python3 tools/make_images.py og
      → assets/og/series.png  홈 공유 그림(1200×630). 홈에 보이는 앱 아이콘(assets/icons/<id>.png)을 한 줄로.
        아이콘을 바꾸거나 apps.json show가 바뀌면 다시 만든다.

  python3 tools/make_images.py feature <앱 id> <대표 이미지 png> [en]
      → assets/games/<id>.webp (영어면 <id>_en.webp)  홈 게임 카드 그림 = 각 앱 docs/store/feature 그림(1024×500) 사본.
        영어 대표 이미지가 따로 있는 앱만 en을 만든다 (없으면 영어 홈도 한국어 그림).
        스토어 대표 이미지를 바꾸면 같이 바꾼다.
"""
import json
import os
import sys

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BG = (0x1A, 0x16, 0x30)
SHADOW = (0x0D, 0x0B, 0x1C)


def rounded(im, radius):
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius, fill=255)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.paste(im, (0, 0), mask)
    return out


def make_og():
    with open(os.path.join(ROOT, "data", "apps.json"), encoding="utf-8") as f:
        apps = [a for a in json.load(f) if a.get("show") and a.get("icon")]
    w, h = 1200, 630
    size, gap = 184, 36
    canvas = Image.new("RGB", (w, h), BG)
    draw = ImageDraw.Draw(canvas)
    total = len(apps) * size + (len(apps) - 1) * gap
    x, y = (w - total) // 2, (h - size) // 2
    for a in apps:
        icon = Image.open(os.path.join(ROOT, a["icon"])).convert("RGBA").resize((size, size), Image.LANCZOS)
        draw.rounded_rectangle((x, y + 8, x + size - 1, y + size + 7), 40, fill=SHADOW)
        canvas.paste(rounded(icon, 40), (x, y), rounded(icon, 40))
        x += size + gap
    out = os.path.join(ROOT, "assets", "og", "series.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    canvas.save(out, optimize=True)
    print("wrote", os.path.relpath(out, ROOT))


def make_feature(app_id, src, lang=""):
    im = Image.open(src).convert("RGB")
    if im.size != (1024, 500):
        im = im.resize((1024, 500), Image.LANCZOS)
    name = f"{app_id}_en.webp" if lang == "en" else f"{app_id}.webp"
    out = os.path.join(ROOT, "assets", "games", name)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    im.save(out, quality=88, method=6)
    print("wrote", os.path.relpath(out, ROOT))


def main():
    args = sys.argv[1:]
    if args[:1] == ["og"]:
        make_og()
    elif args[:1] == ["feature"] and len(args) in (3, 4):
        make_feature(args[1], args[2], args[3] if len(args) == 4 else "")
    else:
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
