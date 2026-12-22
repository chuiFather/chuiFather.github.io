"""사이트에 쓰는 게임 그림을 옆 폴더의 앱 저장소에서 뽑아 assets/art/<앱 id>/ 에 넣는다 (Pillow 필요).

  python3 tools/make_art.py [앱 id ...]     저장소들이 이 폴더와 같은 곳에 있어야 한다 (우주정거장 폴더 이름 = android)

도트 그림은 원래 크기 그대로 두고 화면에서 정수배로 키운다 (assets/site.css의 .px).
screen_<ko|en>_<n>.webp = 게임 화면. 스토어 스크린샷을 새로 찍으면 다시 돌린다.
크루·친구를 새로 공개하면 wall.png(모두 모인 그림)도 다시 만들어진다. 아직 공개 안 한 크루는 넣지 않는다.
"""
import glob
import os
import re
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPOS = os.path.dirname(ROOT)
R = {"station": "android", "survivors": "pom-survivors", "defense": "pom-defense", "puzzle": "pom-merge",
     "town": "pom-town", "expedition": "pom-Roguelike", "idle": "pom-idle"}


def src(app, rel):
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
    save(a, "bg.webp", Image.open(src(a, D + "bg_mine.webp")).convert("RGB"), quality=78)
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
    ground = Image.new("RGBA", (256, 256))
    for i, k in enumerate(("ground_park", "ground_park_a", "ground_park_b", "ground_park")):
        ground.paste(g(k), (i % 2 * 128, i // 2 * 128))
    save(a, "ground.png", ground.convert("RGB"))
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
    ko = ["battle_park", "battle_levelup", "battle_evolved", "battle_owner", "menu_select"]
    screens(a, [f"app/build/shots/{x}.png" for x in ko], ["app/build/playthrough/en_home.png", "app/build/playthrough/en_select.png",
                                                          "app/build/playthrough/en_bestiary.png", "app/build/playthrough/en_shop.png"])


def defense():
    a, C = "defense", "app/src/main/assets/cartoon/"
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
    battle = ["build/store_shots/park10/app_battle_mid.png", "build/store_shots/house10/app_battle_merge.png", "build/store_shots/house10/app_battle_boss.png"]
    screens(a, battle + ["app/build/menus/01_worldmap.png", "app/build/menus/03_crew.png"],
            [f"app/build/menus_en/{x}.png" for x in ("01_worldmap", "03_crew", "31_result_mythic", "05_recruit", "10_daily")])


def puzzle():
    a, C = "puzzle", "tools/assets/cartoon-puzzle/"
    bg = Image.open(src(a, C + "scenes/home_day.png")).convert("RGB")
    save(a, "bg.webp", bg.resize((1920, round(bg.height * 1920 / bg.width)), Image.LANCZOS), quality=80)
    for k in ("chui_1", "coco_0", "bori_0", "happy_0", "momo_0", "mandu_0", "leo_0"):
        save(a, k.replace("_0", "") + ".webp", load(src(a, C + f"sprites/player_{k}.png")), quality=88)
    fr = sorted(f for f in glob.glob(src(a, C + "sprites/player_*_0.png")) if "bearcut" not in f)
    save(a, "wall.webp", wall([(lambda m: m.resize((round(m.width * .34), round(m.height * .34)), Image.LANCZOS))(load(f)) for f in fr], 13, 142), quality=84)
    print("  친구", len(fr))
    for m in ("slide", "park", "sort", "line", "escape", "drop", "block", "conveyor"):
        save(a, f"mode_{m}.webp", load(src(a, f"app/src/main/res/drawable-nodpi/mode_{m}.webp")), quality=88)


def town():
    a, C = "town", "app/src/main/assets/cartoon/"
    save(a, "bg.webp", Image.open(src(a, C + "chui_town_v1/scenes/loading.png")).convert("RGB").resize((720, 1280), Image.LANCZOS), quality=82)
    save(a, "cut_4.webp", Image.open(src(a, "docs/art/chui-town-v2/cutscenes/cut_open_4.png")).convert("RGB"), quality=82)
    st = load(src(a, C + "chui_town_v1/staff_apron.png"))  # 256칸, 한 마리 = 눈 뜬 그림 + 감은 그림
    ims = []
    for y in range(st.height // 256):
        for x in range(0, st.width // 256, 2):
            c = st.crop((x * 256, y * 256, x * 256 + 256, y * 256 + 256))
            if c.getbbox():
                ims.append(c.resize((120, 120), Image.LANCZOS))
    save(a, "wall.webp", wall(ims, 9, 120), quality=84)
    print("  직원", len(ims))
    n = ["2_day", "7_farm", "4_research", "5_staff", "6_decor"]
    screens(a, [f"app/build/storeshots/ko_{x}.png" for x in n], [f"app/build/storeshots/en_{x}.png" for x in n])


def expedition():
    save("expedition", "key.webp", Image.open(src("expedition", "docs/store/feature_play_1024x500.png")).convert("RGB"), quality=86)


def idle():
    for i in (1, 3, 5, 8):
        save("idle", f"cut_{i}.webp", Image.open(src("idle", f"app/src/main/assets/e2/cut_{i}.webp")).convert("RGB"), quality=86)


if __name__ == "__main__":
    for name in sys.argv[1:] or R:
        globals()[name]()
