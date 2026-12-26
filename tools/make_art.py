"""사이트에 쓰는 게임 그림을 옆 폴더의 앱 저장소에서 뽑아 assets/art/<앱 id>/ 에 넣는다 (Pillow 필요).

  python3 tools/make_art.py [앱 id ...]     저장소들이 이 폴더와 같은 곳에 있어야 한다 (우주정거장 폴더 이름 = android)

도트 그림은 원래 크기 그대로 두고 화면에서 정수배로 키운다 (assets/site.css의 .px).
screen_<ko|en>_<n>.webp = 게임 화면. 스토어 스크린샷을 새로 찍으면 다시 돌린다 (화면 원본 위치가 바뀌면 SHOTS도).
크루·친구를 새로 공개하면 wall.png(모두 모인 그림)도 다시 만들어진다. 아직 공개 안 한 크루는 넣지 않는다.
"""
import glob
import io
import os
import re
import subprocess
import sys

from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPOS = os.path.dirname(ROOT)
R = {"station": "android", "survivors": "pom-survivors", "defense": "pom-defense", "puzzle": "pom-merge",
     "expedition": "pom-Roguelike", "idle": "pom-idle"}


SHOTS = "collab/준비/2026-12-26/"  # 12-26 새 화면 원본 (디펜스·서바이버즈 영어·길냥이). 다음에 새로 찍으면 그 폴더로


def src(app, rel):
    if rel.startswith(SHOTS):
        return os.path.join(REPOS, rel)
    return os.path.join(REPOS, R[app], rel)


def load(path):
    return Image.open(path).convert("RGBA")


def save(app, name, im, **kw):
    out = os.path.join(ROOT, "assets", "art", app, name)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if name.endswith(".webp"):
        im.save(out, quality=kw.get("quality", 82), method=6)
    else:
        im.save(out, optimize=True)
    print("%-34s %4dx%-4d %4d KB" % (app + "/" + name, im.width, im.height, os.path.getsize(out) // 1024))


def fit_w(im, w):
    return im if im.width <= w else im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)


def strip(frames):
    """같은 크기 칸으로 가로로 잇기 (가운데·아래 맞춤)."""
    w, h = max(f.width for f in frames), max(f.height for f in frames)
    o = Image.new("RGBA", (w * len(frames), h))
    for i, f in enumerate(frames):
        o.paste(f, (i * w + (w - f.width) // 2, h - f.height))
    return o


def cut(path, cell, idx, cols=0):
    """칸 시트에서 idx칸들만 꺼내 같은 여백으로 자르고 가로로 잇는다."""
    im = path if isinstance(path, Image.Image) else load(path)
    cols = cols or im.width // cell
    cs = [im.crop((i % cols * cell, i // cols * cell, (i % cols + 1) * cell, (i // cols + 1) * cell)) for i in idx]
    bs = [c.getbbox() for c in cs]
    box = (min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs))
    return strip([c.crop(box) for c in cs])


def mirror(im, w=0, h=0):
    """옆(아래)으로 뒤집어 이어 붙여 이음매 없이 반복되는 그림."""
    o = Image.new(im.mode, (im.width * (2 if w else 1), im.height * (2 if h else 1)))
    o.paste(im, (0, 0))
    if w:
        o.paste(ImageOps.mirror(im), (im.width, 0))
    if h:
        o.paste(ImageOps.flip(o.crop((0, 0, o.width, im.height))), (0, im.height))
    return o


def wall(ims, cols, cell):
    """모두 모인 그림: 칸 크기 cell, 아래 맞춤."""
    o = Image.new("RGBA", (cols * cell, -(-len(ims) // cols) * cell))
    for i, im in enumerate(ims):
        o.paste(im, (i % cols * cell + (cell - im.width) // 2, i // cols * cell + cell - im.height))
    return o


def screens(app, ko, en):
    for lang, files in (("ko", ko), ("en", en)):
        for i, f in enumerate(files, 1):
            save(app, f"screen_{lang}_{i}.webp", fit_w(Image.open(src(app, f)).convert("RGB"), 540), quality=80)


def atlas(path_txt, path_png, page=False):
    """atlas.txt: 이름 [쪽] x y w h … → 잘라 주는 함수."""
    rows = {}
    for line in open(path_txt, encoding="utf-8"):
        p = line.split()
        if len(p) >= 5:
            rows[p[0]] = [int(float(v)) for v in p[1:6 if page else 5]]
    pages = {}

    def get(name):
        r = rows[name]
        n = r[0] if page else 0
        if n not in pages:
            pages[n] = load(path_png % n if page else path_png)
        x, y, w, h = r[1:5] if page else r[:4]
        return pages[n].crop((x, y, x + w, y + h))
    get.names = list(rows)
    return get


def station():
    a, D = "station", "app/src/main/res/drawable-nodpi/"
    save(a, "bg.png", Image.open(src(a, D + "bg_mine.webp")).convert("RGB"))  # 320×180칸, 화면에서 정수배
    save(a, "chui.png", strip([load(src(a, D + f"captain_r7_{i}.png")) for i in (0, 1)]))
    pose = load(src(a, D + "captain_r7_pose.png"))  # 엎드림·기지개·잠 × 2
    save(a, "sleep.png", pose.crop((128, 0, 192, 32)))
    crew = ["shiba", "calico", "corgi", "blue", "dalmatian", "siamese", "samoyed", "bengal_brown", "beagle", "ragdoll_seal",
            "husky", "bombay", "golden", "sphynx"]
    save(a, "crew.png", strip([load(src(a, D + f"crew_{k}_gear.png")) for k in crew]))
    kt = open(src(a, "core/src/main/kotlin/com/chuifather/pomstation/core/Crew.kt"), encoding="utf-8").read()
    keys = [m.group(1) for m in re.finditer(r'^    [A-Z][A-Z0-9_]*\("([a-z0-9_]+)", CrewKind\.[^\n]*', kt, re.M)
            if "limited" not in m.group(0) and int((re.search(r"wave = (\d)", m.group(0)) or [0, 0])[1]) <= 1]
    n = int(re.search(r"공개된 크루 (\d+)종", open(src(a, "docs/odds.md"), encoding="utf-8").read()).group(1))
    if len(keys) != n:
        raise SystemExit(f"공개된 크루 수가 확률 문서와 다름: {len(keys)} != {n} (make_art.py의 wave 기준을 고치세요)")
    save(a, "wall.png", wall([load(src(a, D + f"crew_{k}.png")) for k in keys], 23, 32))
    names = ["1_mine", "3_crew", "4_recruit", "5_explore", "8_puzzle"]
    screens(a, [f"docs/store/raw/{x}.png" for x in names], [f"docs/store/raw_en/{x}.png" for x in names])


def survivors():
    a = "survivors"
    g = atlas(src(a, "app/src/main/assets/atlas.txt"), src(a, "app/src/main/assets/atlas.png"))
    save(a, "ground.png", Image.open(src(a, "app/src/main/assets/field_park.png")).convert("RGB").quantize(64))
    save(a, "chui.png", strip([g(f"player_chui_{i}") for i in range(4)]))
    for m in ("pigeon", "crow", "squirrel", "king_pigeon", "raccoon"):
        save(a, m + ".png", strip([g(f"mob_{m}_{i}") for i in (0, 1)]))
    for k, n in (("deco_park_0", "tree"), ("obst_park_2", "tree2"), ("obst_park_1", "bush")):
        save(a, n + ".png", g(k))
    world = open(src(a, "core/src/main/kotlin/com/chuifather/pomsurvivors/core/WorldData.kt"), encoding="utf-8").read()
    dlc = set(re.findall(r'\("([a-z]+)", [^\n]*dlc = true', world))
    players = [k for k in g.names if re.fullmatch(r"player_[a-z]+_0", k) and k[7:-2] not in dlc | {"owner"}]
    save(a, "wall.png", wall([g(k) for k in players], 12, 30))
    print("  친구", len(players))
    battle = ["battle_park", "battle_levelup", "battle_evolved", "battle_owner"]
    screens(a, [f"app/build/shots/{x}.png" for x in battle + ["menu_select"]],
            [SHOTS + f"GAME-103/capture_en/{x}.png" for x in battle] + ["app/build/playthrough/en_select.png"])


def defense():
    a, C = "defense", "app/src/main/assets/cartoon/"
    park = Image.open(src(a, C + "bg/park.jpg")).convert("RGB")  # 새 전투 배경에서 수풀·잔디·길
    save(a, "hedge.webp", mirror(park.crop((70, 0, 820, 262)), w=1), quality=80)
    save(a, "grass.webp", mirror(park.crop((142, 340, 758, 900)), w=1, h=1), quality=72)
    save(a, "path.webp", mirror(park.crop((150, 262, 740, 326)), w=1), quality=84)
    idle = load(src(a, "tools/assets/cartoon-handoff/packages/crew-chui-recovered-v1/crew-chui/atlas/chui-idle.png"))
    cells = [idle.crop((x, y, x + 536, y + 536)) for y in (0, 536) for x in (0, 536)]
    box = [min(c.getbbox()[0] for c in cells), min(c.getbbox()[1] for c in cells), max(c.getbbox()[2] for c in cells), max(c.getbbox()[3] for c in cells)]
    save(a, "chui.webp", strip([c.crop(box) for c in cells]), quality=88)
    mob = atlas(src(a, C + "enemies.txt"), src(a, C + "enemies_%d.png"), page=True)
    for m in ("king_pigeon", "squirrel", "pigeon", "crow", "raccoon"):
        save(a, m + ".webp", strip([mob(f"mob_{m}_{i}") for i in range(4)]), quality=88)
    fx = atlas(src(a, C + "fx.txt"), src(a, C + "fx_%d.png"), page=True)
    for c in ("mythic", "rare", "legend", "hero"):
        save(a, f"cushion_{c}.webp", fx("ui_cushion_" + c), quality=88)
    ui = sorted(glob.glob(src(a, C + "crew_ui/*.png")))
    for k in ("tori", "samsaek", "saja", "coco", "golden"):
        save(a, k + ".webp", load(src(a, C + f"crew_ui/{k}.png")), quality=88)
    face = cells[0].crop(box).crop((140, 0, 378, 238))  # 사이트 머리 표시·파비콘
    save("series", "face.png", face.resize((128, 128), Image.LANCZOS))
    save(a, "wall.webp", wall([load(f).resize((112, 112), Image.LANCZOS) for f in ui], 14, 116), quality=84)
    print("  크루", len(ui))
    shots = ["park10/app_battle_mid", "house10/app_battle_merge", "skyfortress10/app_battle_boss", "park10/app_battle_recipe"]
    screens(a, *([SHOTS + f"GAME-98/{lang}/{x}.png" for x in shots[:3]] + [f"app/build/{menus}/01_worldmap.png", SHOTS + f"GAME-98/{lang}/{shots[3]}.png"]
                 for lang, menus in (("ko", "menus"), ("en", "menus_en"))))


def puzzle():
    a, C = "puzzle", "tools/assets/cartoon-puzzle/"
    bg = Image.open(src(a, C + "scenes/home_day.png")).convert("RGB")
    save(a, "bg.webp", bg.resize((1920, round(bg.height * 1920 / bg.width)), Image.LANCZOS), quality=80)
    for k in ("chui_1", "coco_0", "bori_0", "happy_0", "momo_0", "mandu_0", "leo_0"):
        save(a, k.replace("_0", "") + ".webp", load(src(a, C + f"sprites/player_{k}.png")), quality=88)
    fr = sorted(f for f in glob.glob(src(a, C + "sprites/player_*_0.png")) if "bearcut" not in f)
    save(a, "wall.webp", wall([(lambda m: m.resize((round(m.width * .34), round(m.height * .34)), Image.LANCZOS))(load(f)) for f in fr], 13, 142), quality=84)
    print("  친구", len(fr))
    S = "app/build/storeshots/"  # pages.json 퍼즐 8가지 순서
    names = ["2_slide", "3_park", "4_sort", "5_line", "", "7_drop", "8_block", "6_conveyor"]
    screens(a, *([S + f"{lang}_{x}.png" if x else escape for x in names]
                 for lang, escape in (("ko", "app/build/escape/06_stage40.png"), ("en", SHOTS + "GAME-93/capture_en/06_stage40.png"))))


def expedition():
    a, C = "expedition", "app/src/main/assets/cartoon/"
    b = Image.open(src(a, C + "battle-backdrops-v1/fantasy_1.jpg")).convert("RGB").crop((0, 560, 900, 1560))
    wide = Image.new("RGB", (1595, 1000))  # 왼쪽 450·오른쪽 245칸은 뒤집어 이음 (성이 두 번 보이지 않게)
    wide.paste(ImageOps.mirror(b.crop((0, 0, 450, 1000))), (0, 0))
    wide.paste(b, (450, 0))
    wide.paste(ImageOps.mirror(b.crop((655, 0, 900, 1000))), (1350, 0))
    save(a, "bg.webp", wide, quality=80)
    for n, d in (("chui", "chui-bard-v2"), ("sikbbang", "sikbbang-knight-v1"), ("mong", "mong-archer-v1"), ("happy", "happy-priest-v1")):
        save(a, n + ".webp", cut(src(a, C + d + "/atlas.webp"), 192, range(4)), quality=88)
    for n, i in (("slime", 0), ("mushroom", 8), ("frog", 16)):
        save(a, n + ".webp", cut(src(a, C + "fantasy-act1-enemies-v1/atlas.webp"), 192, [i]), quality=88)
    friends = sorted(d for d in os.listdir(src(a, C)) if re.fullmatch(r"[a-z]+-(warrior|archer|rogue|bard|mage|priest|knight)-v\d", d))
    ims = []
    for d in friends:
        im = cut(src(a, C + d + "/atlas.webp"), 192, [0])
        im.thumbnail((116, 116), Image.LANCZOS)
        ims.append(im)
    save(a, "wall.webp", wall(ims, 14, 124), quality=84)
    print("  친구", len(ims))
    names = ["03_battle", "02_map", "01_village", "50_world_select"]
    screens(a, *([f"app/build/playthrough/{lang}_{x}.png" for x in names] for lang in ("ko", "en")))


def idle():
    a, E = "idle", "app/src/main/assets/e2/"

    def draft(name):  # 큰 원화는 그림 브랜치에만 있다
        ref = "origin/art/duo-style-s1-71673a3:docs/drafts/" + name + ".png"
        return Image.open(io.BytesIO(subprocess.run(["git", "-C", src(a, ""), "show", ref], capture_output=True, check=True).stdout)).convert("RGBA")
    scene, floor = (Image.open(src(a, E + f"{k}_park.webp")).convert("RGBA") for k in ("scene", "floor"))
    o = Image.new("RGBA", (1080, 720))
    o.paste(scene, (0, 0))
    o.alpha_composite(floor.crop((0, 0, 1080, 174)), (0, 546))
    save(a, "bg.webp", o.convert("RGB"), quality=84)
    for n in ("chui", "cat"):
        save(a, n + ".webp", cut(draft(f"b-e2-battle/e2_{n}"), 256, range(6)), quality=88)
    mobs = draft("e2-chapters/mobs_park")
    for i, n in enumerate(("mosquito", "pigeon", "squirrel", "crow", "bee", "frog")):
        save(a, n + ".webp", cut(mobs, 256, [i]), quality=88)
    save(a, "boss.webp", cut(draft("e2-chapters/bosses_park"), 384, [0]), quality=88)
    rows = {p[0]: int(p[1]) for p in (x.split() for x in open(src(a, E + "field.txt"), encoding="utf-8")) if len(p) == 3}
    pages = [load(src(a, E + f"field_{i}.webp")) for i in range(3)]
    pets = [cut(pages[v // 144], 128, [v % 144]) for k, v in rows.items() if k.startswith("pet_")]
    save(a, "wall.webp", wall(pets, 12, 88), quality=86)
    print("  동료", len(pets))
    res = "app/src/main/res/mipmap-xxxhdpi/ic_launcher_"
    icon = load(src(a, res + "background.png")).resize((432, 432))
    icon.alpha_composite(load(src(a, res + "foreground.png")))
    icon.crop((72, 72, 360, 360)).resize((512, 512), Image.LANCZOS).convert("RGB").save(os.path.join(ROOT, "assets", "icons", "idle.png"), optimize=True)
    for i in (1, 3, 5, 8):
        save(a, f"cut_{i}.webp", Image.open(src(a, E + f"cut_{i}.webp")).convert("RGB"), quality=86)
    P = "app/build/playthrough/"
    screens(a, [SHOTS + f"GAME-95/capture_ko/field_{x}.png" for x in ("park", "night")] + [P + f"ko_{x}.png" for x in ("02_train", "04_gear", "08_prestige")],
            [SHOTS + f"GAME-95/capture_en/field_{x}.png" for x in ("park", "night")] + [P + f"en_{x}.png" for x in ("0_train", "1_gear", "4_prestige")])


if __name__ == "__main__":
    for name in sys.argv[1:] or R:
        globals()[name]()
