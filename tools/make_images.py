"""공유 그림 만들기 (Pillow 필요: pip install pillow)

  python3 tools/make_images.py feature <앱 id> <대표 이미지 png> [en]
      → assets/games/<id>.webp (영어면 <id>_en.webp)  게임 페이지 공유 그림 = 각 앱 docs/store/feature 그림(1024×500) 사본.
        영어 대표 이미지가 따로 있는 앱만 en을 만든다 (없으면 영어 페이지도 한국어 그림).
        스토어 대표 이미지를 바꾸면 같이 바꾼다.
"""
import os
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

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
    if args[:1] == ["feature"] and len(args) in (3, 4):
        make_feature(args[1], args[2], args[3] if len(args) == 4 else "")
    else:
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
