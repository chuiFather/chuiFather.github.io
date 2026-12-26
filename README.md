# chuiFather.github.io

츄이 시리즈 공식 홈페이지 (GitHub Pages). 규칙은 chui-series `SERIES.md` §5·§13.

## 이 저장소가 만드는 것 (2026-12-22 전면 재구성, 12-26 새 게임 화면으로 교체)
홈(`/`, `/en/`) · 게임 소개(`/<앱>/`, `/<앱>/en/`. 홈에 보이는 시리즈는 6종, 카페는 개발을 멈춰 주소만 남김) · 업데이트 기록(`/updates/`) · 모든 페이지의 틀. 처리방침·확률의 **본문**만 앱 저장소가 만든다.

- 콘셉트: "츄이는 게임마다 직업이 달라요". 첫 화면 = 게임마다 문 하나(`DOORS`), 그 아래 = 게임마다 한 화면 가득 그 게임 세계(`SCENES`). 사이트 바탕은 흰색, 색은 게임 그림이 낸다
- 고치는 순서: `data/` 또는 `tools/` 수정 → `python3 tools/make_home.py` → `python3 tools/check_site.py`(링크·그림·앵커, 문서 본문이 바뀌었는지) → 커밋
  - `data/apps.json`: 앱 목록. `show`(홈에 보일지) · `status`(`released`/`testing`/`dev`, `ended` = 개발을 멈춤) · `collab_live`(콜라보 코드 공개, 출시 뒤 그 앱에 새 콜라보가 들어간 버전이 나가면 true)
  - `data/pages.json`: 게임 소개 글(츄이의 직업, 한 줄, 숫자, 하는 일, 친구들 그림, 문서 링크). 하는 일 n번째 = `assets/art/<id>/screen_<언어>_<n>.webp`. **크루 수 같은 숫자가 바뀌면 여기도**
  - `data/notices.json`: 공지. `app` = `series`(사이트에만) 또는 앱 id (그 앱 Firebase `notices`에도)
  - `data/coupons.json`: 쿠폰. `builtin: true` = 앱 core에 든 영구 쿠폰(사이트에만), 아니면 Firebase `coupons`에도. 기간 지난 쿠폰은 페이지가 알아서 숨김
  - `data/updates.json`: 앱 업데이트 소식 (앱 저장소 스크립트가 채움)
- Firebase에 넣을 값: `python3 tools/firebase_values.py [앱 id]` → 그 앱 Remote Config에 게시 (`collab_partners`·`notices`·`coupons`)
- 모양 `assets/site.css`, 동작 `assets/site.js`(쿠폰 기간·복사·누르면 뛰는 츄이·움직임 끄기·앱 공유 링크 `?from=friend|collab` → Play 유입 이름)
- 그림
  - `assets/art/<id>/` = `python3 tools/make_art.py [앱 id]` (Pillow). 옆 폴더의 앱 저장소에서 뽑는다. 크루가 늘거나 스토어 화면을 새로 찍으면 다시 (화면 원본 폴더 = 스크립트의 `SHOTS`)
  - `assets/icons/<id>.png` = 각 앱 `docs/store/icon_512.png` 사본 (확정된 것만)
  - `assets/games/<id>.webp`(영어 `<id>_en.webp`) = 게임 페이지 공유 그림: `python3 tools/make_images.py feature <id> <png> [en]`. 스토어 대표 이미지를 바꾸면 같이
  - `assets/og/series.png` = 홈 공유 그림: `node tools/make_og.mjs`
- `sitemap.xml`·`robots.txt`도 `make_home.py`가 만든다. 홈에 안 보이는 앱(`show: false`) 폴더는 sitemap에서 뺀다
- 새 게임을 홈에 보이려면: `apps.json` `show: true` + `pages.json` + `make_art.py` 함수 + `make_home.py`의 `DOORS`·`SCENES` + `site.css`의 `.g-<id>` 색
- 접근성: 글자 대비 4.5 이상, 누르는 곳 44px 이상, 키보드 포커스 표시, "동작 줄이기" 설정이면 움직임 없음. 확인 폭 1440·1024·820·768·390·320

## 처리방침·확률 페이지 (본문 = 각 앱 저장소 `tools/store/make_site.py`)
- 앱 저장소에서 `make_site.py` → `docs/site/`의 `privacy/`·`odds/`(와 영어)를 여기 같은 경로에 복사 → **반드시 `make_home.py`를 다시 돌린다** (본문은 그대로 두고 사이트 틀을 씌움)
- 앱 스크립트가 만드는 소개 `index.html`은 이제 안 쓴다. 복사해도 `make_home.py`가 다시 쓴다
- 앱 저장소 스크립트는 `index.html`·`sitemap.xml`·`robots.txt`·`data/`·`tools/`·`assets/`를 덮어쓰지 않는다

## 츄이의 우주정거장 (`/station/`, 처리방침·확률은 루트 경로 유지)
- https://chuifather.github.io/station/ — 게임 소개 (영어 `/station/en/`)
- https://chuifather.github.io/privacy/ — 개인정보처리방침 (영어 `/en/privacy/`), 확률 `/odds/`·`/en/odds/`
- https://chuifather.github.io/app-ads.txt — AdMob

파일은 게임 저장소 `chuiFather/space-pom-station`의 `python3 tools/store/make_site.py` → `docs/site/` 에서 만든다. 원본 문서: `docs/privacy-policy.md`·`docs/privacy-policy-en.md`·`docs/odds.md`. 복사할 것: `docs/site/`의 `privacy/`·`odds/`·`en/privacy/`·`en/odds/`·`station/` (루트 `index.html`·`en/index.html`은 만들지 않는다).

## 츄이 디펜스 (`/defense/`)
- https://chuifather.github.io/defense/privacy/ — 개인정보처리방침
- https://chuifather.github.io/defense/odds/ — 모집 확률
- https://chuifather.github.io/defense/en/ — 영어 (privacy/·odds/)

파일은 게임 저장소 `chuiFather/pom-defense`의 `python3 tools/store/make_site.py` → `docs/site/defense/`에서 만든다. 원본: `docs/privacy-policy.md`·`docs/privacy-policy.en.md`, `docs/odds.md`(영어 확률표는 같은 숫자 + 앱 strings 영어 이름).

## 츄이 서바이버즈 (`/survivors/`)
- https://chuifather.github.io/survivors/ — 게임 소개
- https://chuifather.github.io/survivors/privacy/ — 개인정보처리방침 (게임 설정 화면 버튼이 이 주소를 엶)

파일은 게임 저장소 `chuiFather/pom-survivors`의 `python3 tools/store/make_site.py` → `docs/site/survivors/`에서 만든다. 원본: `docs/privacy-policy.md`.

## 따끈따끈 츄이카페 (`/town/`, 12-25 개발을 멈춤 — 홈·메뉴에서 뺌, 테스트판이 여는 처리방침은 그대로 둔다)
- https://chuifather.github.io/town/ — 게임 소개 (영어 `/town/en/`)
- https://chuifather.github.io/town/privacy/ — 개인정보처리방침 (영어 `/town/en/privacy/`, 게임 설정 화면 버튼이 이 주소를 엶)

파일은 게임 저장소 `chuiFather/pom-town`의 `python3 tools/store/make_site.py` → `docs/site/town/`에서 만든다. 원본: `docs/privacy-policy.md`·`docs/privacy-policy-en.md`.

## 츄이의 퍼즐놀이 (`/puzzle/`)
- https://chuifather.github.io/puzzle/ — 게임 소개 (영어 `/puzzle/en/`), 처리방침 `/puzzle/privacy/`·`/puzzle/en/privacy/`

파일은 게임 저장소 `chuiFather/pom-merge`의 `python3 tools/store/make_site.py` → `docs/site/puzzle/` (아이콘·대표 그림 사본 포함).

## 츄이 원정대 (`/roguelike/`, 홈에 "출시 준비 중")
- https://chuifather.github.io/roguelike/ — 게임 소개 (영어 `/roguelike/en/`), 처리방침 `/roguelike/privacy/`·`/roguelike/en/privacy/`

파일은 게임 저장소 `chuiFather/pom-Roguelike`의 `python3 tools/store/make_site.py` → `docs/site/roguelike/`.

## 츄이와 길냥이 (`/idle/`, 홈에 "출시 준비 중")
- https://chuifather.github.io/idle/ — 게임 소개 (영어 `/idle/en/`), 처리방침 `/idle/privacy/`·`/idle/en/privacy/`, 뽑기 확률 `/idle/odds/`·`/idle/en/odds/`

파일은 게임 저장소 `chuiFather/pom-idle`의 `python3 tools/store/make_site.py` → `docs/site/idle/` (소개 `index.html`·`en/index.html`도 같이 복사 — 처리방침·확률 페이지가 링크한다).
