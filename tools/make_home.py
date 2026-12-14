"""츄이 시리즈 홈 (chuifather.github.io 루트) 생성 — chui-series SERIES.md §13

  data/apps.json     앱 목록 (show = 홈에 보일지, status = released/testing/dev, collab_live = 콜라보 코드 공개)
  data/notices.json  공지 [{"app","id","date","title","body","title_en","body_en"}]  app = "series" 또는 앱 id
  data/updates.json  게임별 업데이트 기록 [{"app","id","version","date","title","body","title_en","body_en"}] (SERIES.md §15)
                     앱 저장소 스크립트가 채운다 (우주정거장: tools/store/export_updates.py). 앱 안 업데이트 소식과 같은 글
  data/coupons.json  쿠폰 [{"app","code","reward","amount","start","end","label","label_en","builtin"}]
                     reward·amount = 앱 core 보상 key·수량 (Firebase용), label = 사이트에 보일 보상 글
                     builtin = true면 앱 core에 들어 있는 영구 쿠폰 (Firebase에 안 넣음, 사이트에만 보임)
                     end 없으면 영구. 기간은 한국 시간 기준, 페이지가 열릴 때 지난 쿠폰은 숨김
  assets/icons/<id>.png   앱 아이콘 (각 앱 docs/store/icon_512.png 사본)
  assets/games/<id>.webp  게임 카드 그림 (각 앱 docs/store 대표 이미지 사본, 영어 그림이 있으면 <id>_en.webp) — tools/make_images.py
  assets/og/series.png    공유 그림 (아이콘 한 줄) — tools/make_images.py og

  → index.html (한국어), en/index.html (영어), updates/index.html·en/updates/index.html (업데이트 기록),
    sitemap.xml (사이트 전체 페이지 + 한/영 짝 hreflang), robots.txt.
    앱별 페이지(station/ survivors/ defense/ …)와 privacy/·odds/는 각 앱 저장소가 만든다.
    앱 저장소가 새 페이지를 복사해 넣으면 이 스크립트를 다시 돌려 sitemap.xml에 넣는다.

python3 tools/make_home.py   (표준 라이브러리만)
"""
import html
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://chuifather.github.io/"
CONTACT = "polalis715@gmail.com"
OG_IMAGE = "assets/og/series.png"  # 1200×630


def load(name):
    with open(os.path.join(ROOT, "data", name), encoding="utf-8") as f:
        return json.load(f)


T = {
    "ko": {
        "title": "츄이 시리즈", "page_title": "츄이 시리즈 | 포메라니안 츄이의 강아지·고양이 모바일 게임",
        "lead": "흰색·검은색 파티 포메라니안 <b>츄이</b>와 강아지·고양이 친구들이 나오는 모바일 게임",
        "desc": "흰색·검은색 파티 포메라니안 츄이가 나오는 모바일 게임 시리즈. 출시 게임: {names}. 공지·쿠폰·콜라보 코드도 한곳에서 볼 수 있어요.",
        "news": "공지", "games": "게임", "coupons": "쿠폰", "collab": "콜라보 코드",
        "no_news": "아직 공지가 없어요.", "no_coupons": "지금 받을 수 있는 쿠폰이 없어요.",
        "no_collab": "콜라보 코드는 게임이 출시되면 여기에 올라와요.",
        "coupon_how": "게임 <b>설정 → 쿠폰 입력</b>에 넣으면 받을 수 있어요. 쿠폰 하나는 한 번만 받을 수 있어요.",
        "collab_how": "다른 츄이 게임의 <b>설정 → 쿠폰 입력</b>에 넣으면 그 게임에서 선물을 받아요.",
        "status": {"released": "출시", "testing": "출시 준비 중", "dev": "개발 중"},
        "play": "Google Play", "onestore": "원스토어", "store_label": "{name} {store}에서 받기",
        "more": "게임 소개",
        "forever": "기간 없음", "copy": "복사", "copied": "복사했어요", "copy_fail": "직접 복사해 주세요",
        "copy_label": "{code} 코드 복사", "copied_sr": "{code} 코드를 복사했어요.",
        "copy_fail_sr": "{code} 코드를 선택했어요. 직접 복사해 주세요.",
        "privacy": "개인정보처리방침", "contact": "문의", "other": "English", "other_href": "en/", "other_lang": "en",
        "series_tag": "츄이 시리즈", "dev": "개발자 chuiFather · 흑백너구리",
        "updates": "업데이트 기록", "no_updates": "아직 업데이트 기록이 없어요.", "home": "츄이 시리즈 홈",
        "updates_desc": "츄이 시리즈 게임({names})의 업데이트 내용을 버전별로 모았어요. 게임 안 업데이트 소식과 같은 글이에요.",
        "skip": "본문으로 건너뛰기", "og_alt": "츄이 시리즈 게임 아이콘", "locale": "ko_KR", "other_locale": "en_US",
        "sep": "·",
    },
    "en": {
        "title": "Chui Series", "page_title": "Chui Series | Mobile Games Starring Chui the Pomeranian",
        "lead": "Mobile games starring <b>Chui</b>, a black-and-white parti Pomeranian, with dog and cat friends",
        "desc": "Mobile games starring Chui, a black-and-white parti Pomeranian. Out now: {names}. News, coupons and collab codes in one place.",
        "news": "News", "games": "Games", "coupons": "Coupons", "collab": "Collab Codes",
        "no_news": "No news yet.", "no_coupons": "No coupons available right now.",
        "no_collab": "Collab codes will appear here once each game is released.",
        "coupon_how": "Enter a code in the game under <b>Settings → Coupon</b>. Each coupon can be used once.",
        "collab_how": "Enter a code in another Chui game under <b>Settings → Coupon</b> to get a gift in that game.",
        "status": {"released": "Out now", "testing": "Coming soon", "dev": "In development"},
        "play": "Google Play", "onestore": "ONE store", "store_label": "Get {name} on {store}",
        "more": "About the Game",
        "forever": "No end date", "copy": "Copy", "copied": "Copied!", "copy_fail": "Copy it yourself",
        "copy_label": "Copy code {code}", "copied_sr": "Copied code {code}.",
        "copy_fail_sr": "Selected code {code}. Copy it yourself.",
        "privacy": "Privacy", "contact": "Contact", "other": "한국어", "other_href": "../", "other_lang": "ko",
        "series_tag": "Chui Series", "dev": "Developer chuiFather · Black and White Raccoon",
        "updates": "Update History", "no_updates": "No updates yet.", "home": "Chui Series home",
        "updates_desc": "Version-by-version update notes for every Chui game ({names}), the same notes you see in each game.",
        "skip": "Skip to content", "og_alt": "Chui series game icons", "locale": "en_US", "other_locale": "ko_KR",
        "sep": ",",
    },
}

CSS = """
:root{--bg:#1a1630;--panel:#26204a;--panel2:#2f2858;--edge:#4a3f8a;--text:#ecebf7;--muted:#b9b4d6;--gold:#ffcd75;--gold2:#ffe3a6;--gold3:#c9963f;--cyan:#73eff7;--green:#a7f070;--shadow:#0d0b1c;--ease:cubic-bezier(.23,1,.32,1);color-scheme:dark}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
@media (prefers-reduced-motion:no-preference){html{scroll-behavior:smooth}}
body{margin:0;background:var(--bg);color:var(--text);word-break:keep-all;overflow-wrap:break-word;
font:16px/1.7 -apple-system,"Apple SD Gothic Neo","Noto Sans KR","Malgun Gothic",sans-serif}
[hidden]{display:none!important}
.sr-only{position:absolute;width:1px;height:1px;margin:-1px;padding:0;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap;border:0}
.skip{position:absolute;left:12px;top:-80px;z-index:9;background:var(--gold);color:var(--bg);padding:10px 16px;border-radius:10px;font-weight:700;text-decoration:none}
.skip:focus{top:12px}
:focus-visible{outline:3px solid var(--cyan);outline-offset:3px}
main,header.top{max-width:900px;margin:0 auto;padding:0 16px}
header.top{padding-top:28px}
main{padding-bottom:64px}
h1,h2,h3,.btn,.chip{font-family:"Jua",-apple-system,"Apple SD Gothic Neo","Noto Sans KR",sans-serif;font-weight:400}
h1{color:var(--gold);font-size:2.4rem;line-height:1.2;margin:0;text-shadow:0 3px 0 var(--shadow);text-wrap:balance}
h2{color:var(--gold);font-size:1.45rem;line-height:1.3;margin:2.6rem 0 .8rem;scroll-margin-top:16px;text-shadow:0 2px 0 var(--shadow)}
h3{margin:0;font-size:1.2rem;line-height:1.3;color:var(--text)}
p{margin:0}
a{color:var(--cyan);text-underline-offset:3px}
.muted{color:var(--muted)}.small{font-size:.85rem}
.titlebar{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
.lead{color:var(--muted);margin-top:6px;font-size:1.05rem}.lead b{color:var(--text)}
nav{display:flex;gap:8px;flex-wrap:wrap;margin-top:18px}
.chip{display:inline-flex;align-items:center;min-height:44px;padding:0 16px;border:2px solid var(--edge);border-radius:999px;background:var(--panel);color:var(--text);text-decoration:none;font-size:1rem;transition:border-color 150ms ease,transform 150ms var(--ease)}
.chip:active{transform:scale(.97)}
.card{background:var(--panel);border:2px solid var(--edge);border-radius:14px;padding:16px;box-shadow:0 4px 0 var(--shadow)}
.stack>.card+.card{margin-top:12px}
.games{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:16px}
.game{display:flex;flex-direction:column;padding:0;overflow:hidden}
.game .art{display:block;width:100%;height:auto;aspect-ratio:1024/500;background:var(--panel2);border-bottom:2px solid var(--edge)}
.game .body{display:flex;flex-direction:column;gap:10px;flex:1;padding:14px 16px 16px}
.head{display:flex;gap:12px;align-items:center;min-width:0}
.head img{width:52px;height:52px;border-radius:12px;flex:none}
.tagline{color:var(--muted);font-size:.85rem;margin-top:2px}
.badge{display:inline-block;font-size:.75rem;line-height:1.6;padding:0 8px;border-radius:99px;border:1px solid var(--muted);color:var(--muted);margin-right:6px;vertical-align:1px}
.badge.released{border-color:var(--green);color:var(--green)}
.desc{font-size:.92rem}
.foot{margin-top:auto;display:flex;flex-direction:column;gap:8px;padding-top:2px}
.stores{display:flex;gap:8px}
.btn{flex:1;display:inline-flex;align-items:center;justify-content:center;min-height:46px;padding:0 12px;border-radius:12px;font-size:1.05rem;line-height:1.2;text-align:center;text-decoration:none;touch-action:manipulation;-webkit-tap-highlight-color:transparent;transition:transform 140ms var(--ease),filter 140ms ease,background-color 140ms ease}
.btn-play{color:var(--bg);background:linear-gradient(var(--gold2),var(--gold) 60%);box-shadow:0 3px 0 var(--gold3)}
.btn-store{color:var(--text);background:var(--panel2);border:2px solid var(--cyan)}
.btn:active{transform:translateY(2px) scale(.98)}
.more{display:flex;gap:4px 16px;flex-wrap:wrap;font-size:.88rem}
.more a{display:inline-flex;align-items:center;min-height:40px}
.news .date,.meta{color:var(--muted);font-size:.85rem}
.news h3{color:var(--gold);font-size:1.1rem;margin:2px 0 4px}
.ver{color:var(--cyan);font-weight:700}
.how{color:var(--muted);font-size:.92rem;margin:-.2rem 0 .9rem}.how b{color:var(--text)}
.codes{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:12px}
.code{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:8px 0 6px}
.code code{display:inline-flex;align-items:center;min-height:44px;font:700 1.08rem/1.3 ui-monospace,Menlo,Consolas,monospace;color:var(--cyan);background:var(--panel2);padding:0 12px;border-radius:10px;letter-spacing:.04em;overflow-wrap:anywhere;user-select:all}
.reward{font-size:.92rem}
button.copy{display:inline-grid;align-items:center;justify-items:center;min-height:44px;padding:0 16px;font:700 .95rem/1 -apple-system,"Apple SD Gothic Neo","Noto Sans KR","Malgun Gothic",sans-serif;color:var(--bg);background:var(--gold);border:0;border-radius:10px;box-shadow:0 3px 0 var(--gold3);cursor:pointer;touch-action:manipulation;-webkit-tap-highlight-color:transparent;transition:transform 140ms var(--ease),background-color 160ms ease,box-shadow 160ms ease}
button.copy>span{grid-area:1/1;transition:opacity 160ms ease,transform 200ms var(--ease)}
button.copy .l-done{opacity:0;transform:translateY(4px)}
button.copy.done{background:var(--green);box-shadow:0 3px 0 #5f9a35}
button.copy.done .l-copy{opacity:0;transform:translateY(-4px)}
button.copy.done .l-done{opacity:1;transform:none}
button.copy:active{transform:translateY(2px) scale(.97)}
@media (hover:hover) and (pointer:fine){
.chip:hover{border-color:var(--cyan)}
.btn-play:hover,button.copy:hover{filter:brightness(1.06)}
.btn-store:hover{background:#3a3170}
a:hover{text-decoration-thickness:2px}
}
footer{max-width:900px;margin:0 auto;padding:1rem 16px 48px;font-size:.85rem;color:var(--muted)}
footer .line{border-top:2px solid var(--edge);padding-top:1rem}
footer a{color:var(--muted)}
@media (max-width:480px){h1{font-size:2rem}header.top{padding-top:20px}}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{transition-duration:.01ms!important;animation-duration:.01ms!important}}
"""

JS = """
(function(){
  // 쿠폰 기간: 한국 시간 날짜(YYYY-MM-DD)로 비교, 지난 것·아직인 것은 숨김
  var now=new Date(Date.now()+9*3600*1000).toISOString().slice(0,10);
  var shown=0;
  document.querySelectorAll('[data-start]').forEach(function(el){
    var s=el.getAttribute('data-start')||'', e=el.getAttribute('data-end')||'';
    var ok=(!s||s<=now)&&(!e||now<=e);
    el.hidden=!ok; if(ok) shown++;
  });
  var empty=document.getElementById('no-coupons');
  if(empty) empty.hidden=shown>0;
  // 코드 복사: 성공하면 버튼이 잠깐 "복사했어요"로 바뀌고 화면 읽기에도 알림. 안 되면 코드를 선택해 둠
  var status=document.getElementById('copy-status');
  function say(msg){status.textContent='';setTimeout(function(){status.textContent=msg},60)}
  function legacy(t){
    var a=document.createElement('textarea');a.value=t;a.setAttribute('readonly','');
    a.style.position='fixed';a.style.top='0';a.style.opacity='0';document.body.appendChild(a);a.select();
    var ok=false;try{ok=document.execCommand('copy')}catch(e){}
    document.body.removeChild(a);return ok;
  }
  function copy(t){
    if(navigator.clipboard&&window.isSecureContext)
      return navigator.clipboard.writeText(t).catch(function(){if(!legacy(t))throw new Error('copy')});
    return legacy(t)?Promise.resolve():Promise.reject(new Error('copy'));
  }
  document.querySelectorAll('button[data-copy]').forEach(function(b){
    var timer, done=b.querySelector('.l-done');
    b.addEventListener('click',function(){
      var t=b.getAttribute('data-copy');
      copy(t).then(function(){
        done.textContent=COPY.done; say(COPY.sr.replace('{code}',t));
      },function(){
        var c=b.parentNode.querySelector('code'), r=document.createRange(), s=window.getSelection();
        r.selectNodeContents(c); s.removeAllRanges(); s.addRange(r);
        done.textContent=COPY.fail; say(COPY.fail_sr.replace('{code}',t));
      }).then(function(){
        b.classList.add('done'); clearTimeout(timer);
        timer=setTimeout(function(){b.classList.remove('done')},1800);
      });
    });
  });
})();
"""


def esc(s):
    return html.escape(s or "", quote=True)


def pick(d, key, lang):
    return d.get(f"{key}_en") if lang == "en" and d.get(f"{key}_en") else d.get(key, "")


def exists(rel):
    return os.path.exists(os.path.join(ROOT, rel))


def art_for(app_id, lang):
    """게임 카드·구조화 데이터 그림: 영어 그림이 있으면 영어 홈에서 그것을, 없으면 한국어 그림."""
    if lang == "en" and exists(f"assets/games/{app_id}_en.webp"):
        return f"assets/games/{app_id}_en.webp"
    return f"assets/games/{app_id}.webp" if exists(f"assets/games/{app_id}.webp") else ""


def game_page(a, lang):
    """앱 소개 페이지 경로 (사이트 루트 기준). 영어 홈에서는 영어 소개(<앱>/en/)가 있으면 그것을."""
    if not a.get("page"):
        return ""
    if lang == "en" and exists(a["page"] + "en/index.html"):
        return a["page"] + "en/"
    return a["page"]


def head(lang, title, desc, path, alt_path):
    """title·description·canonical·hreflang·Open Graph·Twitter 카드 (path = 사이트 루트 기준 경로)."""
    t = T[lang]
    ko_path, en_path = (path, alt_path) if lang == "ko" else (alt_path, path)
    return f"""<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="theme-color" content="#1a1630">
<link rel="canonical" href="{SITE}{path}">
<link rel="alternate" hreflang="ko" href="{SITE}{ko_path}"><link rel="alternate" hreflang="en" href="{SITE}{en_path}"><link rel="alternate" hreflang="x-default" href="{SITE}{ko_path}">
<meta property="og:type" content="website"><meta property="og:site_name" content="{esc(t["title"])}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{SITE}{path}"><meta property="og:locale" content="{t["locale"]}"><meta property="og:locale:alternate" content="{t["other_locale"]}">
<meta property="og:image" content="{SITE}{OG_IMAGE}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{esc(t["og_alt"])}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{esc(title)}"><meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{SITE}{OG_IMAGE}"><meta name="twitter:image:alt" content="{esc(t["og_alt"])}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Jua&display=swap" rel="stylesheet">
<style>{CSS}</style>"""


def footer(lang, up, apps):
    t = T[lang]
    privacy = " · ".join(
        f'<a href="{up}{esc(a["page"] if a["id"] != "station" else "")}{"en/" if lang == "en" else ""}privacy/">{esc(pick(a, "name", lang))}</a>'
        for a in apps if a.get("page"))
    return (f'<footer><div class="line">{t["dev"]} · {t["contact"]} <a href="mailto:{CONTACT}">{CONTACT}</a><br>'
            f'{t["privacy"]}: {privacy}</div></footer>')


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
        if game_page(a, lang):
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
    up = "../" if lang == "en" else ""
    all_apps = load("apps.json")
    apps = [a for a in all_apps if a.get("show")]
    by_id = {a["id"]: a for a in all_apps}

    def app_name(app_id):
        if app_id == "series":
            return t["series_tag"]
        a = by_id.get(app_id)
        return pick(a, "name", lang) if a else app_id

    # 공지 (최신 순, 그 언어 제목이 없으면 안 보임 — SERIES.md §6 notices와 같은 규칙)
    notices = sorted(load("notices.json"), key=lambda n: (n.get("date", ""), n.get("id", 0)), reverse=True)
    rows = []
    for n in notices:
        title = n.get("title_en") if lang == "en" else n.get("title")
        if not title:
            continue
        body = n.get("body_en") if lang == "en" else n.get("body")
        rows.append(f'<article class="card news"><p class="date"><time datetime="{esc(n.get("date"))}">{esc(n.get("date"))}</time> · {esc(app_name(n.get("app")))}</p>'
                    f'<h3>{esc(title)}</h3><p>{esc(body)}</p></article>')
    news_html = f'<div class="stack">{"".join(rows[:10])}</div>' if rows else f'<p class="muted">{t["no_news"]}</p>'

    update_apps = {u["app"] for u in load_updates()}

    # 게임 (출시 게임은 스토어 버튼이 먼저 보이게)
    cards = []
    for i, a in enumerate(apps):
        name = pick(a, "name", lang)
        stores = []
        if a["status"] == "released":
            for key, cls in (("play", "btn-play"), ("onestore", "btn-store")):
                if a.get(key):
                    label = t["store_label"].format(name=name, store=t[key])
                    href = a[key]
                    if key == "play" and a["id"] == "station":
                        href += "&referrer=utm_source%3Dseries_home%26utm_campaign%3Dstation_013"
                    elif key == "play" and a["id"] == "survivors":
                        href += "&referrer=utm_source%3Dseries_home%26utm_campaign%3Dsurvivors_011"
                    stores.append(f'<a class="btn {cls}" href="{esc(href)}" aria-label="{esc(label)}">{t[key]}</a>')
        more = []
        if game_page(a, lang):
            more.append(f'<a href="{up}{esc(game_page(a, lang))}">{t["more"]}</a>')
        if a["id"] in update_apps:
            more.append(f'<a href="updates/#{esc(a["id"])}">{t["updates"]}</a>')
        art = art_for(a["id"], lang)
        lazy = "" if i == 0 else ' loading="lazy"'
        art_html = f'<img class="art" src="{up}{esc(art)}" alt="" width="1024" height="500" decoding="async"{lazy}>' if art else ""
        icon = f'<img src="{up}{esc(a["icon"])}" alt="" width="52" height="52">' if a.get("icon") else ""
        foot = (f'<div class="stores">{"".join(stores)}</div>' if stores else "") + \
               (f'<p class="more">{"".join(more)}</p>' if more else "")
        cards.append(
            f'<article class="card game">{art_html}<div class="body">'
            f'<div class="head">{icon}<div><h3>{esc(name)}</h3>'
            f'<p class="tagline"><span class="badge {esc(a["status"])}">{t["status"][a["status"]]}</span>{esc(pick(a, "tagline", lang))}</p></div></div>'
            f'<p class="desc">{esc(pick(a, "desc", lang))}</p>'
            f'<div class="foot">{foot}</div></div></article>')
    games_html = f'<div class="games">{"".join(cards)}</div>'

    def code_box(code):
        label = t["copy_label"].format(code=code)
        return (f'<div class="code"><code translate="no">{esc(code)}</code>'
                f'<button type="button" class="copy" data-copy="{esc(code)}" aria-label="{esc(label)}">'
                f'<span class="l-copy">{t["copy"]}</span><span class="l-done" aria-hidden="true">{t["copied"]}</span></button></div>')

    # 쿠폰 (기간은 페이지 JS가 판단)
    rows = []
    seen = set()
    for c in load("coupons.json"):
        # 보상이 여러 개인 쿠폰은 같은 code 줄이 여러 개 (Firebase용) → 사이트에는 한 번만
        if (c["app"], c["code"]) in seen:
            continue
        seen.add((c["app"], c["code"]))
        period = f'{esc(c.get("start", ""))} ~ {esc(c["end"])}' if c.get("end") else t["forever"]
        rows.append(
            f'<div class="card" data-start="{esc(c.get("start", ""))}" data-end="{esc(c.get("end", ""))}">'
            f'<p class="meta">{esc(app_name(c["app"]))} · {period}</p>'
            f'{code_box(c["code"])}'
            f'<p class="reward">{esc(pick(c, "label", lang))}</p></div>')
    coupons_html = (f'<p class="how">{t["coupon_how"]}</p><div class="codes">' + "".join(rows) + '</div>' +
                    f'<p id="no-coupons" class="muted"{" hidden" if rows else ""}>{t["no_coupons"]}</p>')

    # 콜라보 코드: 출시됐고 콜라보를 연 앱만 (SERIES.md §7, 출시 뒤에만 공개)
    live = [a for a in all_apps if a["status"] == "released" and a.get("collab_live")]
    rows = [f'<div class="card"><p class="meta">{esc(pick(a, "name", lang))}</p>{code_box(a["collab_code"])}</div>'
            for a in live]
    collab_html = (f'<p class="how">{t["collab_how"]}</p><div class="codes">' + "".join(rows) + '</div>') if rows \
        else f'<p class="muted">{t["no_collab"]}</p>'

    path = "en/" if lang == "en" else ""
    alt = "" if lang == "en" else "en/"
    desc = t["desc"].format(names=released_names(apps, lang))
    copy_text = json.dumps({"done": t["copied"], "fail": t["copy_fail"], "sr": t["copied_sr"], "fail_sr": t["copy_fail_sr"]},
                           ensure_ascii=False)

    return f"""<!doctype html>
<html lang="{lang}"><head>{head(lang, t["page_title"], desc, path, alt)}
{structured_data(lang, apps)}
</head><body>
<a class="skip" href="#main">{t["skip"]}</a>
<header class="top">
<div class="titlebar"><h1>{t["title"]}</h1><a class="chip" href="{t["other_href"]}" hreflang="{t["other_lang"]}" lang="{t["other_lang"]}">{t["other"]}</a></div>
<p class="lead">{t["lead"]}</p>
<nav aria-label="{t["title"]}"><a class="chip" href="#games">{t["games"]}</a><a class="chip" href="#news">{t["news"]}</a><a class="chip" href="#coupons">{t["coupons"]}</a><a class="chip" href="#collab">{t["collab"]}</a><a class="chip" href="updates/">{t["updates"]}</a></nav>
</header>
<main id="main">
<h2 id="games">{t["games"]}</h2>
{games_html}
<h2 id="news">{t["news"]}</h2>
{news_html}
<h2 id="coupons">{t["coupons"]}</h2>
{coupons_html}
<h2 id="collab">{t["collab"]}</h2>
{collab_html}
</main>
{footer(lang, up, apps)}
<p id="copy-status" class="sr-only" role="status" aria-live="polite"></p>
<script>var COPY={copy_text};{JS}</script></body></html>
"""


def load_updates():
    path = os.path.join(ROOT, "data", "updates.json")
    return load("updates.json") if os.path.exists(path) else []


def build_updates(lang):
    """게임별 업데이트 기록 (최신 순). 앱 안 업데이트 소식과 같은 글 (SERIES.md §15)."""
    t = T[lang]
    up = "../../" if lang == "en" else "../"
    by_app = {}
    for u in load_updates():
        by_app.setdefault(u["app"], []).append(u)
    apps = load("apps.json")
    sections = []
    names = []
    for a in apps:
        rows = sorted(by_app.get(a["id"], []), reverse=True,
                      key=lambda u: (u.get("date", ""), tuple(int(x) if x.isdigit() else 0 for x in u["version"].split(".")), u.get("id", 0)))
        cards = []
        for u in rows:
            title = pick(u, "title", lang)
            body = esc(pick(u, "body", lang)).replace("\n", "<br>")
            cards.append(f'<article class="card news"><p class="date"><span class="ver">v{esc(u["version"])}</span> '
                         f'<time datetime="{esc(u.get("date"))}">{esc(u.get("date"))}</time></p>'
                         f'<h3>{esc(title)}</h3><p>{body}</p></article>')
        if cards:
            names.append(pick(a, "name", lang))
            sections.append(f'<h2 id="{esc(a["id"])}">{esc(pick(a, "name", lang))}</h2><div class="stack">' + "".join(cards) + "</div>")
    content = "".join(sections) or f'<p class="muted">{t["no_updates"]}</p>'
    sep = ", " if lang == "en" else "·"
    path = "en/updates/" if lang == "en" else "updates/"
    alt = "updates/" if lang == "en" else "en/updates/"
    title = f'{t["updates"]} | {t["title"]}'
    other_href = "../../updates/" if lang == "en" else "../en/updates/"
    return f"""<!doctype html>
<html lang="{lang}"><head>{head(lang, title, t["updates_desc"].format(names=sep.join(names)), path, alt)}
</head><body>
<a class="skip" href="#main">{t["skip"]}</a>
<header class="top">
<div class="titlebar"><h1>{t["updates"]}</h1><a class="chip" href="{other_href}" hreflang="{t["other_lang"]}" lang="{t["other_lang"]}">{t["other"]}</a></div>
<nav aria-label="{t["title"]}"><a class="chip" href="../">{t["home"]}</a></nav>
</header>
<main id="main">
{content}
</main>
{footer(lang, up, [a for a in apps if a.get("show")])}
</body></html>
"""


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


def write(path, text):
    out = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(out) or ROOT, exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("wrote", path)


def main():
    write("updates/index.html", build_updates("ko"))
    write("en/updates/index.html", build_updates("en"))
    write("index.html", build("ko"))
    write("en/index.html", build("en"))
    write("sitemap.xml", build_sitemap())
    write("robots.txt", ROBOTS)


if __name__ == "__main__":
    main()
