"""츄이 시리즈 사이트 생성 (chuifather.github.io) — chui-series SERIES.md §13

  data/apps.json     앱 목록 (show = 홈에 보일지, status = released/testing/dev, collab_live = 콜라보 코드 공개, 스토어 주소)
  data/pages.json    게임 소개 글 (츄이의 직업, 한 줄, 하는 일 + 화면 번호, 친구들 그림, 문서 링크)
  data/notices.json  공지 [{"app","id","date","title","body","title_en","body_en"}]  app = "series" 또는 앱 id
  data/updates.json  게임별 업데이트 기록 [{"app","id","version","date","title","body","title_en","body_en"}] (SERIES.md §15)
                     앱 저장소 스크립트가 채운다 (우주정거장: tools/store/export_updates.py). 앱 안 업데이트 소식과 같은 글
  data/coupons.json  쿠폰 [{"app","code","reward","amount","start","end","label","label_en","builtin"}]
                     reward·amount = 앱 core 보상 key·수량 (Firebase용), label = 사이트에 보일 보상 글
                     builtin = true면 앱 core에 들어 있는 영구 쿠폰 (Firebase에 안 넣음, 사이트에만 보임)
                     end 없으면 영구. 기간은 한국 시간 기준, 페이지가 열릴 때 지난 쿠폰은 숨김
  assets/site.css·site.js  모든 페이지 공통 모양·동작 (앱 저장소의 처리방침·확률 페이지도 이 파일을 쓴다)
  assets/art/<id>/         게임 그림 (tools/make_art.py가 앱 저장소에서 뽑음)
  assets/icons/<id>.png    앱 아이콘 (각 앱 docs/store/icon_512.png 사본)
  assets/games/<id>.webp   공유 그림 (각 앱 docs/store 대표 이미지 사본, 영어 그림이 있으면 <id>_en.webp) — tools/make_images.py
  assets/og/series.png     홈 공유 그림 — tools/make_og.mjs

  → 홈(/, /en/), 업데이트 기록(/updates/, /en/updates/), 게임 소개(/<앱>/, /<앱>/en/), sitemap.xml, robots.txt.
    처리방침·확률 페이지(privacy/·odds/)는 본문을 각 앱 저장소의 tools/store/make_site.py가 만들고, 여기서 사이트 틀만 다시 씌운다.

python3 tools/make_home.py   (표준 라이브러리만)
"""
import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://chuifather.github.io/"
CONTACT = "polalis715@gmail.com"
OG_IMAGE = "assets/og/series.png"  # 1200×630
DIRS = {"expedition": "roguelike/"}  # 앱 id와 폴더 이름이 다른 것
CAMPAIGN = {"station": "station_013", "survivors": "survivors_011"}  # Play 유입 이름 (없으면 앱 id)


def load(name):
    with open(os.path.join(ROOT, "data", name), encoding="utf-8") as f:
        return json.load(f)


T = {
    "ko": {
        "title": "츄이 시리즈", "page_title": "츄이 시리즈 | 포메라니안 츄이의 강아지·고양이 모바일 게임",
        "h1": "츄이는 게임마다 직업이 달라요",
        "lead": "흑백 포메라니안 츄이가 나오는 안드로이드 게임 모음이에요. 지금 {n}개를 무료로 받을 수 있고, {m}개를 더 준비하고 있어요.",
        "desc": "흑백 포메라니안 츄이가 나오는 모바일 게임 시리즈. 출시 게임: {names}. 쿠폰과 콜라보 코드, 업데이트 소식도 볼 수 있어요.",
        "games": "게임", "coupons": "쿠폰", "news": "소식", "home": "츄이 시리즈 홈", "menu": "사이트 메뉴",
        "other": "EN", "other_full": "English", "other_lang": "en", "skip": "본문으로 건너뛰기",
        "play": "Google Play", "onestore": "원스토어", "store_label": "{name} {store}에서 받기", "soon": "출시 준비 중이에요", "ended": "개발을 멈춘 게임이에요",
        "more": "게임 더 보기", "more_label": "{name} 더 보기",
        "coupon_title": "지금 쓸 수 있는 쿠폰",
        "coupon_how": "게임을 열고 <b>설정 → 쿠폰</b> 칸에 넣으세요. 쿠폰마다 한 번씩 받을 수 있어요.",
        "until": "{d}까지", "forever": "기한 없음", "copy": "복사", "copy_label": "{code} 코드 복사",
        "collab_title": "다른 츄이 게임에 넣는 콜라보 코드",
        "collab_how": "이 코드는 <b>다른</b> 츄이 게임의 쿠폰 칸에 넣어요. 우주정거장 코드를 서바이버즈에 넣으면 서바이버즈에서 선물을 받아요.",
        "no_coupons": "지금 받을 수 있는 쿠폰이 없어요.",
        "news_title": "새로 바뀐 것", "updates": "업데이트 기록", "all_updates": "업데이트 기록 모두 보기", "notice": "공지",
        "updates_desc": "츄이 시리즈 게임({names})의 업데이트 내용을 버전별로 모았어요. 게임 안 업데이트 소식과 같은 글이에요.",
        "older": "지난 업데이트 {n}개 보기", "game_coupons": "{name} 쿠폰", "game_news": "최근 업데이트",
        "others": "츄이의 다른 직업", "wall_alt": "{title} 그림", "shot_alt": "{t} 화면", "comic_title": "츄이가 길냥이를 만난 날",
        "privacy": "개인정보처리방침", "odds": "확률 공개", "contact": "문의",
        "about": "츄이는 흰색과 검은색 털이 섞인 포메라니안이에요. 게임은 츄이를 키우는 사람이 만들어요.",
        "dev": "개발자 chuiFather · 흑백너구리",
        "js": {"copied": "복사했어요", "fail": "직접 복사", "copiedSr": "{code} 코드를 복사했어요.", "failSr": "{code} 코드를 선택했어요. 직접 복사해 주세요.",
               "woof": "멍!", "motionOff": "움직임 끄기", "motionOn": "움직임 켜기"},
        "og_alt": "게임마다 다른 직업을 가진 포메라니안 츄이", "locale": "ko_KR", "other_locale": "en_US", "sep": "·",
    },
    "en": {
        "title": "Chui Series", "page_title": "Chui Series | Mobile Games Starring Chui the Pomeranian",
        "h1": "Chui has a new job in every game",
        "lead": "Android games starring Chui, a black-and-white Pomeranian. {n} are free to download today and {m} more are on the way.",
        "desc": "Mobile games starring Chui, a black-and-white Pomeranian. Out now: {names}. Find coupons, collab codes and update notes here too.",
        "games": "Games", "coupons": "Coupons", "news": "News", "home": "Chui Series home", "menu": "Site menu",
        "other": "한국어", "other_full": "한국어", "other_lang": "ko", "skip": "Skip to content",
        "play": "Google Play", "onestore": "ONE store", "store_label": "Get {name} on {store}", "soon": "Coming soon", "ended": "No longer in development",
        "more": "See the game", "more_label": "See {name}",
        "coupon_title": "Coupons you can use now",
        "coupon_how": "Open the game and enter a code under <b>Settings → Coupon</b>. Each coupon works once.",
        "until": "Until {d}", "forever": "No end date", "copy": "Copy", "copy_label": "Copy code {code}",
        "collab_title": "Collab codes for your other Chui games",
        "collab_how": "Enter these in a <b>different</b> Chui game. Put the Space Station code into Chui Survivors and the gift arrives in Survivors.",
        "no_coupons": "No coupons available right now.",
        "news_title": "What changed lately", "updates": "Update history", "all_updates": "See the full update history", "notice": "Notice",
        "updates_desc": "Version-by-version update notes for every Chui game ({names}), the same notes you see in each game.",
        "older": "Show {n} older updates", "game_coupons": "{name} coupons", "game_news": "Latest updates",
        "others": "Chui's other jobs", "wall_alt": "Picture: {title}", "shot_alt": "Game screen: {t}", "comic_title": "The day Chui met the calico",
        "privacy": "Privacy", "odds": "Odds", "contact": "Contact",
        "about": "Chui is a Pomeranian with a black-and-white coat. The games are made by Chui's human.",
        "dev": "Developer chuiFather · Black and White Raccoon",
        "js": {"copied": "Copied", "fail": "Select it", "copiedSr": "Copied code {code}.", "failSr": "Selected code {code}. Copy it yourself.",
               "woof": "Woof!", "motionOff": "Stop motion", "motionOn": "Play motion"},
        "og_alt": "Chui the Pomeranian with a different job in every game", "locale": "en_US", "other_locale": "ko_KR", "sep": ",",
    },
}

PLAY_ICON = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#00d2ff" d="M4 2.6v18.8c0 .3.1.5.3.7L13.9 12 4.3 1.9c-.2.2-.3.4-.3.7z"/>'
             '<path fill="#00e676" d="M17.2 8.7 6 2.2c-.6-.4-1.2-.5-1.7-.3L13.9 12z"/><path fill="#ff3d47" d="M4.3 22.1c.5.2 1.1.1 1.7-.3l11.2-6.5L13.9 12z"/>'
             '<path fill="#ffd500" d="m21 10.9-3.8-2.2-3.3 3.3 3.3 3.3L21 13.1c.9-.6.9-1.6 0-2.2z"/></svg>')


def esc(s):
    return html.escape(str(s or ""), quote=True)


def pick(d, key, lang):
    return d.get(f"{key}_en") if lang == "en" and d.get(f"{key}_en") else d.get(key, "")


def exists(rel):
    return os.path.exists(os.path.join(ROOT, rel))


def art_for(app_id, lang):
    """공유 그림: 영어 그림이 있으면 영어 페이지에서 그것을, 없으면 한국어 그림."""
    if lang == "en" and exists(f"assets/games/{app_id}_en.webp"):
        return f"assets/games/{app_id}_en.webp"
    return f"assets/games/{app_id}.webp" if exists(f"assets/games/{app_id}.webp") else ""


def folder(a):
    return a.get("page") or DIRS.get(a["id"], a["id"] + "/")


def game_page(a, lang):
    return folder(a) + ("en/" if lang == "en" else "")


def day(d, lang):
    y, m, dd = (int(x) for x in d.split("-"))
    if lang == "ko":
        return f"{y}년 {m}월 {dd}일"
    return f"{'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()[m - 1]} {dd}, {y}"


def games():
    """apps.json + pages.json 합친 목록 (pages.json의 이름·소개는 apps.json이 비어 있을 때만)."""
    pages = load("pages.json")
    out = []
    for a in load("apps.json"):
        p = pages.get(a["id"], {})
        out.append({**p, **{k: v for k, v in a.items() if v != "" or k not in p}, "g": a["id"]})
    return out


# ── 그림 조각 ──
def px(app, name, w, h, n, s, i=0, cls="", style="", say=""):
    """도트 시트의 한 칸 (또는 run이면 이어서 재생)."""
    extra = f' data-say="{esc(say)}"' if say else ""
    return (f'<span class="px {cls}"{extra} style="--w:{w};--h:{h};--n:{n};--s:{s};--m:{max(2, round(s * .58))};--i:{i};'
            f'background-image:url(/assets/art/{app}/{name}.png);{style}"></span>')


def sheet(app, name, w, h, n, dw, cls="", style=""):
    return (f'<span class="sheet {cls}" style="--w:{w};--h:{h};--n:{n};--dw:{dw};'
            f'background-image:url(/assets/art/{app}/{name}.webp);{style}"></span>')


def bg(app, name="bg", w=0, h=0, lazy=True):
    return f'<img class="bg" src="/assets/art/{app}/{name}.webp" alt="" width="{w}" height="{h}" decoding="async"{" loading=" + chr(34) + "lazy" + chr(34) if lazy else ""}>'


def at(x, y, more=""):
    return f"--x:{x};--y:{y};{more}"


def scene_station(lang, lazy):
    spots = [(-4, 14, 5), (11, 4, 5), (22, 17, 5), (66, 15, 5), (76, 3, 5), (86, 16, 5)]
    crew = "".join(px("station", "crew", 32, 32, 14, s, i, "act bob", at(f"{x}%", f"{y}%", f"--t:{1 + i * .13:.2f}s;"), "+1")
                   for i, (x, y, s) in enumerate(spots))
    return f'<span class="bg night"></span><div class="cast">{crew}{px("station", "chui", 32, 32, 2, 7, 0, "act run", at("38%", "3%", "--t:1.1s;"))}</div>'


def scene_survivors(lang, lazy):
    field = "".join(f'<img src="/assets/art/survivors/{n}.png" alt="" width="{w * 4}" height="{h * 4}" style="left:{x + k * 1536}px;top:{y}%">'
                    for k in range(3) for n, w, h, x, y in (("tree", 34, 41, 60, 4), ("tree2", 34, 41, 1300, 58), ("bush", 48, 28, 420, 84), ("tree", 34, 41, 1080, 6)))
    mobs = [("crow", 16, 12, 4, 78, 3.2), ("pigeon", 14, 11, 12, 30, 4.1), ("crow", 16, 12, 22, 88, 3.7), ("squirrel", 17, 15, 6, 54, 4.4),
            ("king_pigeon", 28, 29, 74, 66, 5), ("pigeon", 14, 11, 84, 34, 3.4), ("crow", 16, 12, 66, 12, 3.9), ("raccoon", 17, 11, 88, 82, 4.2),
            ("pigeon", 14, 11, 40, 90, 3.6), ("crow", 16, 12, 24, 12, 4.6), ("squirrel", 17, 15, 90, 14, 3.8)]
    cast = "".join(px("survivors", n, w, h, 2, 4, 0, "mob act run", at(f"{x}%", f"{y}%", f"animation:close {t}s ease-in-out infinite alternate,px-run .45s steps(2) infinite;--cx:{(46 - x) * .9:.0f}px;--cy:{(y - 48) * .8:.0f}px;")) for n, w, h, x, y, t in mobs)
    return (f'<div class="field">{field}</div><div class="cast">{cast}'
            f'{px("survivors", "chui", 21, 18, 4, 8, 0, "act run", at("40%", "42%", "--t:.5s;"))}</div>')


def scene_defense(lang, lazy):
    def unit(name, cushion, x, y, dw, d):
        img = (sheet("defense", "chui", 390, 365, 4, "100%", "run", "--t:2.4s;") if name == "chui" else
               f'<img src="/assets/art/defense/{name}.webp" alt="" width="256" height="256" loading="lazy">')
        return (f'<div class="unit act idle" style="{at(x, y)}--dw:{dw};--d:{d}s;">{img}'
                f'<img class="pad" src="/assets/art/defense/cushion_{cushion}.webp" alt="" width="256" height="112" loading="lazy"></div>')
    crew = "".join(unit(*u) for u in [("tori", "rare", "3%", "57%", "17%", .2), ("saja", "legend", "27%", "61%", "18%", .9), ("samsaek", "hero", "70%", "58%", "17%", .5),
                                      ("coco", "rare", "4%", "33%", "18%", 1.2), ("golden", "legend", "72%", "33%", "19%", .7), ("chui", "mythic", "34%", "32%", "29%", 0)])
    line = [("pigeon", 64, 63, 72), ("squirrel", 94, 87, 96), ("pigeon", 64, 63, 72), ("crow", 80, 69, 86), ("raccoon", 78, 65, 96), ("king_pigeon", 156, 133, 160), ("pigeon", 64, 63, 72), ("squirrel", 94, 87, 96)]
    march = "".join(f'<div class="march act" style="--d:-{i * 3}s">{sheet("defense", n, w, h, 4, f"{dw}px", "run", "--t:.6s;")}</div>' for i, (n, w, h, dw) in enumerate(line))
    return f'<span class="bg grass"></span><span class="hedge"></span><div class="lane">{march}</div><div class="cast">{crew}</div>'


def scene_puzzle(lang, lazy):
    fr = [("coco", 0, 22, 17, .1), ("mandu", 13, 7, 17, .8), ("momo", 27, 24, 15, .4), ("bori", 62, 23, 15, 1.1), ("leo", 70, 6, 18, .6), ("happy", 83, 19, 17, .2)]
    sizes = {"coco": (409, 345), "mandu": (337, 351), "momo": (371, 337), "bori": (366, 342), "leo": (390, 339), "happy": (398, 340), "chui_1": (363, 295)}

    def one(n, x, y, w, d):
        return (f'<img class="act idle" src="/assets/art/puzzle/{n}.webp" alt="" width="{sizes[n][0]}" height="{sizes[n][1]}" loading="lazy" '
                f'style="{at(f"{x}%", f"{y}%")}width:{w}%;height:auto;--d:{d}s">')
    return bg("puzzle", w=1920, h=957, lazy=lazy) + '<div class="cast">' + "".join(one(*f) for f in fr) + one("chui_1", 34, 10, 31, 0) + "</div>"


def scene_idle(lang, lazy):
    def mob(n, w, h, x, y, dw, d):
        return (f'<img class="act idle" src="/assets/art/idle/{n}.webp" alt="" width="{w}" height="{h}" loading="lazy" '
                f'style="{at(f"{x}%", f"{y}%")}width:{dw}%;height:auto;--t:.9s;--d:{d}s">')
    pack = [("mosquito", 167, 144, 52, 41, 12, .3), ("crow", 207, 188, 68, 34, 15, .6), ("bee", 191, 211, 62, 49, 12, .1), ("boss", 316, 369, 74, 13, 29, .5),
            ("squirrel", 203, 192, 60, 19, 16, .8), ("frog", 222, 211, 56, 3, 17, .2), ("pigeon", 201, 191, 74, 2, 16, .4), ("pigeon", 201, 191, 87, 5, 14, .7)]
    return (bg("idle", w=1080, h=720, lazy=lazy) + '<div class="cast">'
            + sheet("idle", "cat", 169, 172, 6, "25%", "act run", at("-2%", "10%", "--t:.95s;"))
            + "".join(mob(*m) for m in pack[:4]) + sheet("idle", "chui", 206, 169, 6, "33%", "act run", at("21%", "4%", "--t:.8s;"))
            + "".join(mob(*m) for m in pack[4:]) + "</div>")


def scene_expedition(lang, lazy):
    def foe(n, w, h, x, y, dw, d):
        return (f'<img class="act idle" src="/assets/art/expedition/{n}.webp" alt="" width="{w}" height="{h}" loading="lazy" '
                f'style="{at(f"{x}%", f"{y}%")}width:{dw}%;height:auto;--d:{d}s">')
    party = [("happy", 129, 141, 0, 23, 1.3), ("mong", 117, 153, 18, 26, 1.1), ("chui", 131, 154, 8, 5, 1.2), ("sikbbang", 137, 153, 29, 7, 1.0)]
    return (bg("expedition", w=1595, h=1000, lazy=lazy) + '<div class="cast">'
            + "".join(sheet("expedition", n, w, h, 4, "23%", "act run", at(f"{x}%", f"{y}%", f"--t:{s}s;")) for n, w, h, x, y, s in party)
            + foe("frog", 115, 92, 80, 27, 17, .6) + foe("mushroom", 131, 118, 60, 25, 18, .2) + foe("slime", 111, 99, 73, 5, 20, .9) + "</div>")


SCENES = {
    "station": scene_station, "survivors": scene_survivors, "defense": scene_defense, "puzzle": scene_puzzle,
    "idle": scene_idle, "expedition": scene_expedition,
    "town": lambda lang, lazy: bg("town", "cut_4", 941, 1672, lazy),
}
FLIP = {"survivors", "puzzle", "expedition"}  # 글 상자가 오른쪽

DOORS = {
    "station": '<span class="bg night"></span>' + px("station", "chui", 32, 32, 2, 5, 0, "who act run", "--t:1.1s;"),
    "survivors": '<span class="bg" style="background:url(/assets/art/survivors/ground.png) 30% 0/1024px;image-rendering:pixelated"></span>'
                 + px("survivors", "chui", 21, 18, 4, 6, 0, "who act run", "--t:.5s;"),
    "defense": '<span class="bg grass"></span><span class="hedge"></span>'
               '<div class="unit who act" style="--dw:min(62%,190px)">' + sheet("defense", "chui", 390, 365, 4, "100%", "run", "--t:2.4s;")
               + '<img class="pad" src="/assets/art/defense/cushion_mythic.webp" alt="" width="256" height="115"></div>',
    "puzzle": bg("puzzle", w=1920, h=957, lazy=False)
              + '<img class="who act" src="/assets/art/puzzle/chui_1.webp" alt="" width="363" height="295" style="width:min(66%,200px);height:auto">',
    "idle": bg("idle", w=1080, h=720, lazy=False) + '<div class="who duo act">' + sheet("idle", "cat", 169, 172, 6, "58%", "run", "--t:.95s;") + sheet("idle", "chui", 206, 169, 6, "78%", "run", "--t:.8s;") + "</div>",
    "expedition": bg("expedition", w=1595, h=1000, lazy=False) + sheet("expedition", "chui", 131, 154, 4, "min(76%,170px)", "who act run", "--t:1.2s;"),
}


# ── 페이지 틀 ──
def head(lang, title, desc, ko_path, en_path, image=None, icon="assets/art/series/face.png"):
    t = T[lang]
    path = ko_path if lang == "ko" else en_path
    img, w, h = (image, 1024, 500) if image else (OG_IMAGE, 1200, 630)
    return f"""<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="/{icon}">
<link rel="canonical" href="{SITE}{path}">
<link rel="alternate" hreflang="ko" href="{SITE}{ko_path}"><link rel="alternate" hreflang="en" href="{SITE}{en_path}"><link rel="alternate" hreflang="x-default" href="{SITE}{ko_path}">
<meta property="og:type" content="website"><meta property="og:site_name" content="{esc(t["title"])}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{SITE}{path}"><meta property="og:locale" content="{t["locale"]}"><meta property="og:locale:alternate" content="{t["other_locale"]}">
<meta property="og:image" content="{SITE}{img}"><meta property="og:image:width" content="{w}"><meta property="og:image:height" content="{h}"><meta property="og:image:alt" content="{esc(t["og_alt"] if not image else title)}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{esc(title)}"><meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{SITE}{img}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+KR:wght@400;600&amp;family=Jua&amp;display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css">"""


def page(lang, title, desc, ko_path, en_path, body, image=None, icon="assets/art/series/face.png", extra="", now=""):
    t = T[lang]
    home = "/en/" if lang == "en" else "/"
    other = "/" + (ko_path if lang == "en" else en_path)
    js = json.dumps(t["js"], ensure_ascii=False)
    cur = lambda k: ' aria-current="page"' if now == k else ""  # noqa: E731
    return f"""<!doctype html>
<html lang="{lang}"><head>{head(lang, title, desc, ko_path, en_path, image, icon)}
{extra}</head><body>
<a class="skip" href="#main">{t["skip"]}</a>
<header class="top"><div class="wrap">
<a class="brand" href="{home}"{' aria-label="' + t["home"] + '"'}><img src="/assets/art/series/face.png" alt="" width="128" height="128"><span>{t["title"]}</span></a>
<nav class="nav" aria-label="{t["menu"]}"><a href="{home}#games"{cur("games")}>{t["games"]}</a><a href="{home}#coupons">{t["coupons"]}</a><a href="{home if now != "updates" else home + "updates/"}{"#news" if now != "updates" else ""}"{cur("updates")}>{t["news"]}</a><a class="lang" href="{other}" hreflang="{t["other_lang"]}" lang="{t["other_lang"]}">{t["other"]}</a></nav>
</div></header>
<main id="main">
{body}
</main>
{footer(lang)}
<p id="status" class="sr-only" role="status"></p>
<script>window.SITE_TEXT={js}</script><script src="/assets/site.js" defer></script>
</body></html>
"""


def footer(lang):
    t = T[lang]
    shown = [a for a in games() if a.get("show")]
    en = lang == "en"

    def li(items):
        return "<ul>" + "".join(f'<li><a href="/{esc(h)}">{esc(n)}</a></li>' for n, h in items) + "</ul>"
    names = [(pick(a, "name", lang), game_page(a, lang)) for a in shown]
    priv = [(pick(a, "name", lang), pick(a, "links", lang)[0][1]) for a in shown]
    odds = [(pick(a, "name", lang), x[1]) for a in shown for x in pick(a, "links", lang) if "odds/" in x[1]]
    sleep = px("station", "sleep", 32, 32, 2, 4, 0, "sleep run", "--t:2.4s;")
    return f"""<footer class="foot"><div class="wrap">
<div>{sleep}<h2>{t["title"]}</h2><p>{t["about"]}</p><p>{t["dev"]}<br>{t["contact"]} <a href="mailto:{CONTACT}">{CONTACT}</a></p><button type="button" data-motion>{t["js"]["motionOff"]}</button></div>
<div><h3>{t["games"]}</h3>{li(names + [(t["updates"], ("en/" if en else "") + "updates/")])}</div>
<div><h3>{t["privacy"]}</h3>{li(priv)}</div>
<div><h3>{t["odds"]}</h3>{li(odds)}</div>
</div></footer>"""


def stores(a, lang, source):
    t = T[lang]
    name = pick(a, "name", lang)
    if a["status"] != "released":
        return f'<p class="soon">{t["ended" if a["status"] == "ended" else "soon"]}</p>'
    out = []
    for key, cls, icon in (("play", "btn-main", PLAY_ICON), ("onestore", "", "")):
        if a.get(key):
            href = a[key]
            if key == "play":
                href += f'&referrer=utm_source%3D{source}%26utm_campaign%3D{CAMPAIGN.get(a["id"], a["id"])}'
            out.append(f'<a class="btn {cls}" href="{esc(href)}" aria-label="{esc(t["store_label"].format(name=name, store=t[key]))}">{icon}{t[key]}</a>')
    return f'<div class="stores">{"".join(out)}</div>'


def world(a, lang, h, lazy=True):
    """게임 세계 한 장면 + 글 상자. h = "h1"(게임 페이지) / "h2"(홈)."""
    t = T[lang]
    name = pick(a, "name", lang)
    more = (f'<a class="more" href="/{game_page(a, lang)}" aria-label="{esc(t["more_label"].format(name=name))}">{t["more"]}</a>' if h == "h2" else "")
    icon = f'<img src="/{esc(a["icon"])}" alt="" width="46" height="46">' if a.get("icon") else ""
    facts = "".join(f"<li>{esc(f)}</li>" for f in pick(a, "facts", lang))
    src = "series_home" if h == "h2" else f'{a["id"]}_site'
    return f"""<section class="world g-{a["g"]}{" flip" if a["id"] in FLIP else ""}" id="{a["id"]}">
<div class="scene s-{a["id"]}" aria-hidden="true">{SCENES[a["id"]](lang, lazy)}</div>
<div class="wrap"><div class="panel"><p class="job">{icon}{esc(pick(a, "job", lang))}</p><{h}>{esc(name)}</{h}><p class="say">{esc(pick(a, "line", lang))}</p>
<ul class="facts">{facts}</ul>{stores(a, lang, src)}{more}</div></div>
</section>"""


# ── 쿠폰·소식 ──
def ticket(a, lang, title, meta, code, attrs=""):
    t = T[lang]
    return (f'<li class="ticket g-{a["g"]}"{attrs}><div class="stub"><img src="/{esc(a["icon"])}" alt="" width="54" height="54" loading="lazy"></div>'
            f'<div class="in"><p>{meta}</p><h3>{esc(title)}</h3><div class="code"><code translate="no">{esc(code)}</code>'
            f'<button type="button" class="btn btn-main" data-copy="{esc(code)}" aria-label="{esc(t["copy_label"].format(code=code))}">{t["copy"]}</button></div></div></li>')


def coupons(lang, only=None):
    t = T[lang]
    by_id = {a["id"]: a for a in games()}
    rows, seen = [], set()
    for c in load("coupons.json"):
        # 보상이 여러 개인 쿠폰은 같은 code 줄이 여러 개 (Firebase용) → 사이트에는 한 번만
        if (c["app"], c["code"]) in seen or (only and c["app"] != only):
            continue
        seen.add((c["app"], c["code"]))
        a = by_id[c["app"]]
        meta = esc(pick(a, "name", lang)) + " · " + (t["until"].format(d=day(c["end"], lang)) if c.get("end") else t["forever"])
        rows.append(ticket(a, lang, pick(c, "label", lang), meta, c["code"], f' data-start="{esc(c.get("start"))}" data-end="{esc(c.get("end"))}"'))
    return "".join(rows)


def collabs(lang, only=None):
    """출시됐고 콜라보를 연 앱만 (SERIES.md §7)."""
    t = T[lang]
    return "".join(ticket(a, lang, pick(a, "name", lang), t["forever"], a["collab_code"])
                   for a in games() if a["status"] == "released" and a.get("collab_live") and (not only or a["id"] == only))


def load_updates():
    path = os.path.join(ROOT, "data", "updates.json")
    return load("updates.json") if os.path.exists(path) else []


def updates_of(app_id):
    return sorted((u for u in load_updates() if u["app"] == app_id), reverse=True,
                  key=lambda u: (u.get("date", ""), tuple(int(x) if x.isdigit() else 0 for x in u["version"].split(".")), u.get("id", 0)))


def news_rows(lang, items):
    """items = [(app 또는 None, 날짜, 제목, 설명, 링크)]"""
    out = []
    for a, date, title, sub, href in items:
        icon = f'/{a["icon"]}' if a else "/assets/art/series/face.png"
        tag, attr = ("a", f' href="{esc(href)}"') if href else ("div", ' class="row"')
        out.append(f'<li><{tag}{attr}><img src="{icon}" alt="" width="56" height="56" loading="lazy"><div><h3>{esc(title)}</h3><p>{esc(sub)}</p></div>'
                   f'<time datetime="{esc(date)}">{day(date, lang)}</time></{tag}></li>')
    return f'<ul class="news">{"".join(out)}</ul>'


def upd_url(lang, app_id=""):
    return ("/en" if lang == "en" else "") + "/updates/" + (f"#{app_id}" if app_id else "")


def released_names(apps, lang):
    sep = T[lang]["sep"] + " " if lang == "en" else T[lang]["sep"]
    return sep.join(pick(a, "name", lang) for a in apps if a["status"] == "released")


def structured_data(lang, apps):
    """Organization + WebSite + 출시 게임 VideoGame. 가격·평점처럼 확인 안 된 값은 넣지 않는다."""
    org = {"@type": "Organization", "@id": SITE + "#org", "name": "chuiFather", "legalName": "흑백너구리",
           "alternateName": ["흑백너구리", "Black and White Raccoon"], "url": SITE, "email": CONTACT}
    site = {"@type": "WebSite", "@id": SITE + "#website", "url": SITE, "name": "츄이 시리즈", "alternateName": "Chui Series",
            "inLanguage": ["ko", "en"], "publisher": {"@id": SITE + "#org"}}
    graph = [org, site]
    for a in apps:
        if a["status"] != "released":
            continue
        g = {"@type": "VideoGame", "name": pick(a, "name", lang), "alternateName": a["name"] if lang == "en" else a.get("name_en", ""),
             "description": pick(a, "desc", lang), "applicationCategory": "GameApplication",
             "operatingSystem": "Android", "gamePlatform": "Android",
             "author": {"@id": SITE + "#org"}, "publisher": {"@id": SITE + "#org"}}
        if a.get("page"):
            g["url"] = SITE + game_page(a, lang)
        if art_for(a["id"], lang):
            g["image"] = SITE + art_for(a["id"], lang)
        stores = [u for u in (a.get("play"), a.get("onestore")) if u]
        if a.get("play"):
            g["installUrl"] = a["play"]
        if stores:
            g["sameAs"] = stores
        graph.append(g)
    data = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":"))
    return '<script type="application/ld+json">' + data.replace("</", "<\\/") + "</script>"


def build(lang):
    t = T[lang]
    apps = [a for a in games() if a.get("show")]
    n = sum(a["status"] == "released" for a in apps)

    def word(k):
        return ["", "One", "Two", "Three", "Four", "Five", "Six", "Seven"][k] if lang == "en" else str(k)
    doors = "".join(f'<li><a class="door g-{a["g"]}" href="#{a["id"]}">{DOORS[a["id"]]}<span class="tag">{esc(pick(a, "job", lang))}<small>{esc(pick(a, "name", lang))}</small></span></a></li>'
                    for a in apps)
    items = []
    for a in apps:
        for u in updates_of(a["id"])[:1]:
            items.append((a, u["date"], pick(u, "title", lang), f'{pick(a, "name", lang)} {u["version"]}', upd_url(lang, a["id"])))
    # 공지 (그 언어 제목이 없으면 안 보임 — SERIES.md §6 notices와 같은 규칙)
    by_id = {a["id"]: a for a in apps}
    for x in load("notices.json"):
        title = x.get("title_en") if lang == "en" else x.get("title")
        if title:
            items.append((by_id.get(x["app"]), x["date"], title, (x.get("body_en") if lang == "en" else x.get("body")) or t["notice"], ""))
    items.sort(key=lambda i: i[1], reverse=True)
    cl = collabs(lang)
    body = f"""<section class="hero"><div class="wrap">
<div class="hero-text"><h1>{t["h1"]}</h1><p>{t["lead"].format(n=word(n), m=word(len(apps) - n).lower())}</p></div>
<ul class="doors" id="games">{doors}</ul>
</div></section>
<div style="height:clamp(56px,8vh,88px)"></div>
{"".join(world(a, lang, "h2") for a in apps)}
<section class="sec soft" id="coupons"><div class="wrap">
<div class="sec-head"><h2>{t["coupon_title"]}</h2><p>{t["coupon_how"]}</p></div>
<ul class="tickets" id="coupon-list">{coupons(lang)}</ul><p class="mute" data-empty="coupon-list" hidden>{t["no_coupons"]}</p>
{f'<div class="sub" id="collab"><h3>{t["collab_title"]}</h3><p>{t["collab_how"]}</p></div><ul class="tickets pair">{cl}</ul>' if cl else ""}
</div></section>
<section class="sec" id="news"><div class="wrap">
<div class="sec-head"><h2>{t["news_title"]}</h2><a href="{upd_url(lang)}">{t["all_updates"]}</a></div>
{news_rows(lang, items[:7])}
</div></section>"""
    return page(lang, t["page_title"], t["desc"].format(names=released_names(apps, lang)), "", "en/", body, extra=structured_data(lang, apps) + "\n")


def wall(a, lang):
    w = a.get("wall")
    if not w:
        return ""
    title = pick(a, "wall_title", lang)
    cells = "".join(f'<i style="--c:{i % w["cols"]};--r:{i // w["cols"]}"></i>' for i in range(w["count"]))
    return (f'<section class="sec gang g-{a["g"]}"><div class="wrap"><div class="sec-head"><h2>{esc(title)}</h2></div>'
            f'<div class="wall{" dots" if w.get("px") else ""}" role="img" aria-label="{esc(T[lang]["wall_alt"].format(title=title))}" '
            f'style="--img:url(/assets/art/{a["id"]}/{w["file"]});--cols:{w["cols"]};--sw:{w["show"]};--mw:{w.get("small", 78)}">{cells}</div></div></section>')


def points(a, lang):
    t = T[lang]
    title = f'<div class="sec-head"><h2>{esc(pick(a, "points_title", lang))}</h2></div>'
    pts = pick(a, "points", lang)
    if not exists(f'assets/art/{a["id"]}/screen_{lang}_{len(pts)}.webp'):
        rows = "".join(f'<li><h3>{esc(p["t"])}</h3><p>{esc(p["d"])}</p></li>' for p in pts)
        return f'<section class="sec g-{a["g"]}"><div class="wrap">{title}<ul class="steps">{rows}</ul></div></section>'
    rows = "".join(f'<li><h3>{esc(p["t"])}</h3><p>{esc(p["d"])}</p><img src="/assets/art/{a["id"]}/screen_{lang}_{i}.webp" alt="{esc(t["shot_alt"].format(t=p["t"]))}" width="540" height="{a.get("shot_h", 960)}" loading="lazy" decoding="async"></li>'
                   for i, p in enumerate(pts, 1))
    return f'<section class="sec g-{a["g"]}"><div class="wrap">{title}<ul class="shots" style="--cols:{len(pts) if len(pts) < 6 else 4}" tabindex="0" aria-label="{esc(pick(a, "points_title", lang))}">{rows}</ul></div></section>'


def build_game(a, lang):
    t = T[lang]
    name = pick(a, "name", lang)
    parts = [world(a, lang, "h1", lazy=False), points(a, lang)]
    if a["id"] == "idle":
        pics = "".join(f'<img src="/assets/art/idle/cut_{i}.webp" alt="" width="720" height="533" loading="lazy">' for i in (1, 3, 5, 8))
        parts.append(f'<section class="sec soft"><div class="wrap"><div class="sec-head"><h2>{t["comic_title"]}</h2></div><div class="comic">{pics}</div></div></section>')
    parts.append(wall(a, lang))
    tickets = coupons(lang, a["id"])
    if tickets:
        cl = collabs(lang, a["id"])
        parts.append(f'<section class="sec soft" id="coupons"><div class="wrap"><div class="sec-head"><h2>{esc(t["game_coupons"].format(name=name))}</h2><p>{t["coupon_how"]}</p></div>'
                     f'<ul class="tickets" id="coupon-list">{tickets}</ul>'
                     + (f'<div class="sub"><h3>{t["collab_title"]}</h3><p>{t["collab_how"]}</p></div><ul class="tickets pair">{cl}</ul>' if cl else "") + "</div></section>")
    ups = updates_of(a["id"])[:3]
    if ups:
        rows = [(a, u["date"], pick(u, "title", lang), u["version"], upd_url(lang, a["id"])) for u in ups]
        parts.append(f'<section class="sec"><div class="wrap"><div class="sec-head"><h2>{t["game_news"]}</h2><a href="{upd_url(lang, a["id"])}">{t["all_updates"]}</a></div>{news_rows(lang, rows)}</div></section>')
    rest = [b for b in games() if b.get("show") and b["id"] != a["id"]]
    links = "".join(f'<li><a class="g-{b["g"]}" href="/{game_page(b, lang)}"><img src="/{b["icon"]}" alt="" width="60" height="60" loading="lazy"><span>{esc(pick(b, "job", lang))}<small>{esc(pick(b, "name", lang))}</small></span></a></li>' for b in rest)
    docs = " ".join(f'<a href="/{esc(h)}">{esc(n)}</a>' for n, h in pick(a, "links", lang))
    parts.append(f'<section class="sec soft"><div class="wrap"><div class="sec-head"><h2>{t["others"]}</h2></div><ul class="others">{links}</ul><p class="mute" style="margin-top:32px;display:flex;flex-wrap:wrap;gap:4px 24px">{esc(name)}: {docs}</p></div></section>')
    return page(lang, f'{name} | {pick(a, "tagline", lang)}', pick(a, "desc", lang), folder(a), folder(a) + "en/", "\n".join(p for p in parts if p),
                image=art_for(a["id"], lang) or None, icon=a.get("icon") or "assets/art/series/face.png", now="games")


def notes(text):
    """업데이트 글: "• "로 시작하는 줄은 목록, 나머지는 문단."""
    out, items = [], []
    for line in text.split("\n") + [""]:
        s = line.strip()
        if re.match(r"[•·-] ", s):
            items.append(f"<li>{esc(s[2:])}</li>")
            continue
        if items:
            out.append(f'<ul>{"".join(items)}</ul>')
            items = []
        if s:
            out.append(f"<p>{esc(s)}</p>")
    return "".join(out)


def build_updates(lang):
    """게임별 업데이트 기록 (최신 순). 앱 안 업데이트 소식과 같은 글 (SERIES.md §15)."""
    t = T[lang]
    apps = [a for a in games() if updates_of(a["id"])]
    jump = "".join(f'<a href="#{a["id"]}"><img src="/{a["icon"]}" alt="" width="40" height="40">{esc(pick(a, "name", lang))}</a>' for a in apps)
    secs = []
    for a in apps:
        arts = [f'<article><p class="ver">{esc(u["version"])} · <time datetime="{esc(u["date"])}">{day(u["date"], lang)}</time></p><h3>{esc(pick(u, "title", lang))}</h3>{notes(pick(u, "body", lang))}</article>'
                for u in updates_of(a["id"])]
        old = f'<details><summary>{t["older"].format(n=len(arts) - 3)}</summary>{"".join(arts[3:])}</details>' if len(arts) > 3 else ""
        secs.append(f'<section class="log" id="{a["id"]}"><header><img src="/{a["icon"]}" alt="" width="76" height="76" loading="lazy"><h2>{esc(pick(a, "name", lang))}</h2></header><div>{"".join(arts[:3])}{old}</div></section>')
    body = f'<div class="wrap"><div class="hero" style="padding-bottom:56px"><h1>{t["updates"]}</h1><nav class="jump" aria-label="{t["games"]}">{jump}</nav></div>{"".join(secs)}</div>'
    return page(lang, f'{t["updates"]} | {t["title"]}', t["updates_desc"].format(names=released_names(apps, lang)), "updates/", "en/updates/", body, now="updates")


# ── sitemap.xml · robots.txt ──
SKIP_DIRS = {".git", ".claude", "data", "tools", "assets"}
ROOT_KO = {"updates/", "privacy/", "odds/"}  # 루트 아래 한국어 페이지 → 영어는 en/ 아래 같은 경로


def site_pages():
    """사이트의 index.html 경로들 (루트 기준, "station/" 꼴). 홈에 안 보이는 앱(show false) 폴더는 뺀다."""
    shown = {a["page"].split("/")[0] for a in load("apps.json") if a.get("show") and a.get("page")}
    allowed = shown | {"en", "updates", "privacy", "odds"}
    pages = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        rel = os.path.relpath(dirpath, ROOT).replace(os.sep, "/")
        rel = "" if rel == "." else rel + "/"
        dirnames[:] = sorted(d for d in dirnames if not (rel == "" and (d in SKIP_DIRS or d not in allowed)))
        if "index.html" in filenames:
            pages.append(rel)
    return sorted(pages, key=lambda p: (p != "", p))


def en_pair(path, pages):
    """한국어 페이지 → 영어 페이지 (없으면 None). 홈 "" ↔ "en/", 루트 updates·privacy·odds ↔ en/…, 앱 "<앱>/…" ↔ "<앱>/en/…"."""
    if path == "":
        cand = "en/"
    elif path.startswith("en/") or "/en/" in path:
        return None
    elif path in ROOT_KO:
        cand = "en/" + path
    else:
        app, _, rest = path.partition("/")
        cand = f"{app}/en/{rest}"
    return cand if cand in pages else None


def build_sitemap():
    pages = site_pages()
    pairs = {}
    for p in pages:
        e = en_pair(p, pages)
        if e:
            pairs[p] = (p, e)
            pairs[e] = (p, e)
    urls = []
    for p in pages:
        links = ""
        if p in pairs:
            ko, en = pairs[p]
            links = (f'<xhtml:link rel="alternate" hreflang="ko" href="{SITE}{ko}"/>'
                     f'<xhtml:link rel="alternate" hreflang="en" href="{SITE}{en}"/>'
                     f'<xhtml:link rel="alternate" hreflang="x-default" href="{SITE}{ko}"/>')
        urls.append(f"<url><loc>{SITE}{p}</loc>{links}</url>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            + "\n".join(urls) + "\n</urlset>\n")


ROBOTS = f"""User-agent: *
Allow: /

Sitemap: {SITE}sitemap.xml
"""


# ── 처리방침·확률: 본문은 앱 저장소가 만든 그대로, 틀만 사이트 모양으로 ──
def wrap_docs():
    """앱 저장소 make_site.py가 만든 문서 페이지에서 제목·설명·본문만 꺼내 공통 틀에 다시 담는다 (여러 번 돌려도 같음)."""
    for a in games():
        for (_, ko), (_, en) in zip(a["links"], a["links_en"]):
            for lang, path in (("ko", ko), ("en", en)):
                with open(os.path.join(ROOT, path, "index.html"), encoding="utf-8") as f:
                    s = f.read()
                m = re.search(r'<article class="doc">(.*)</article>', s, re.S) or re.search(r"<main[^>]*>(.*)</main>", s, re.S)
                title = html.unescape(re.search(r"<title>(.*?)</title>", s, re.S)[1])
                desc = html.unescape(re.search(r'<meta name="description" content="(.*?)"', s, re.S)[1])
                back = f'<p class="wrap back"><a href="/{game_page(a, lang)}">{esc(pick(a, "name", lang))}</a></p>'
                write(path + "index.html", page(lang, title, desc, ko, en, f'{back}\n<article class="doc">{m[1].strip()}</article>',
                                                image=art_for(a["id"], lang) or None, icon=a.get("icon") or "assets/art/series/face.png", now="docs"))


def write(path, text):
    out = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(out) or ROOT, exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("wrote", path)


def main():
    for lang, up in (("ko", ""), ("en", "en/")):
        write(up + "index.html", build(lang))
        write(up + "updates/index.html", build_updates(lang))
        for a in games():
            write(game_page(a, lang) + "index.html", build_game(a, lang))
    wrap_docs()
    write("sitemap.xml", build_sitemap())
    write("robots.txt", ROBOTS)


if __name__ == "__main__":
    main()
