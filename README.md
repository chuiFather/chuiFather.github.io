# chuiFather.github.io

츄이 시리즈 공식 홈페이지 (GitHub Pages). 규칙은 chui-series `SERIES.md` §5·§13.

## 시리즈 홈 (`/`, `/en/`) — 이 저장소가 직접 만든다
- https://chuifather.github.io/ — 게임 목록·공지·쿠폰·콜라보 코드 (영어 `/en/`)
- 원본 = `data/` 세 파일. 고친 뒤 `python3 tools/make_home.py` → `index.html`·`en/index.html` 커밋
  - `data/apps.json`: 앱 목록. `show`(홈에 보일지) · `status`(`released`/`testing`/`dev`) · `collab_live`(콜라보 코드 공개, 출시 뒤 그 앱에 새 콜라보가 들어간 버전이 나가면 true)
  - `data/notices.json`: 공지. `app` = `series`(사이트에만) 또는 앱 id (그 앱 Firebase `notices`에도)
  - `data/coupons.json`: 쿠폰. `builtin: true` = 앱 core에 든 영구 쿠폰(사이트에만), 아니면 Firebase `coupons`에도. 기간 지난 쿠폰은 페이지가 알아서 숨김
- Firebase에 넣을 값: `python3 tools/firebase_values.py [앱 id]` → PC 세션이 그 앱 Remote Config에 게시 (`collab_partners`·`notices`·`coupons`)
- 앱 아이콘 `assets/icons/<id>.png` = 각 앱 `docs/store/icon_512.png` 사본 (확정된 것만)
- 게임 카드 그림 `assets/games/<id>.webp`(영어 그림이 따로 있으면 `<id>_en.webp`) = 각 앱 `docs/store` 대표 이미지(1024×500) 사본: `python3 tools/make_images.py feature <id> <png> [en]` (Pillow). 스토어 대표 이미지를 바꾸면 같이 바꾼다
- 공유 그림 `assets/og/series.png`(1200×630, 홈에 보이는 앱 아이콘 한 줄) = `python3 tools/make_images.py og`. 아이콘·`show`가 바뀌면 다시
- `make_home.py`가 `sitemap.xml`(사이트 전체 페이지, 한/영 짝은 hreflang)·`robots.txt`도 만든다. 앱 저장소가 새 페이지(예: `/<앱>/odds/`)를 복사해 넣으면 `make_home.py`를 다시 돌려 커밋한다. 홈에 안 보이는 앱(`show: false`) 폴더는 sitemap에서 뺀다
- 홈 `<head>`: 제목·설명·canonical·hreflang(ko/en/x-default=ko)·Open Graph·Twitter 카드·구조화 데이터(Organization·WebSite·출시 게임 VideoGame — 가격·평점처럼 확인 안 된 값은 넣지 않음)
- **앱 저장소의 사이트 스크립트는 루트 `index.html`·`en/index.html`·`sitemap.xml`·`robots.txt`·`data/`·`tools/`·`assets/`를 덮어쓰지 않는다.**

## 게임 페이지 공통 (각 앱 저장소 `tools/store/make_site.py`가 만든다)
- 홈과 같은 색·주아 글꼴, 위 메뉴(츄이 시리즈 홈 · 게임 소개 · 다른 언어), 키보드 포커스 표시, 아래 개발자·문의
- `<head>`: 제목·설명·canonical·hreflang(한·영 짝, x-default=한국어)·Open Graph·Twitter 카드. 공유 그림 = `assets/games/<id>.webp`(퍼즐은 자기 폴더 `feature.png`), 사이트에 그림이 없는 앱(원정대·길냥이)은 `assets/og/series.png`. 소개 페이지 아이콘 = `assets/icons/<id>.png` → **이 파일 이름을 바꾸면 앱 스크립트도 같이**
- 스토어 버튼: Play `https://play.google.com/store/apps/details?id=<패키지>`, 원스토어 `https://onesto.re/<PID>` (앱 StoreLink·`data/apps.json`과 같은 형식). 출시 전 앱(카페·원정대·길냥이)은 버튼 없음
- 7개 스크립트가 같은 공통 코드(`사이트 공통 모양` 절)를 쓴다. 고치면 형제 앱 스크립트도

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

## 따끈따끈 츄이카페 (`/town/`, 옛 이름 츄이 마을)
- https://chuifather.github.io/town/ — 게임 소개 (영어 `/town/en/`)
- https://chuifather.github.io/town/privacy/ — 개인정보처리방침 (영어 `/town/en/privacy/`, 게임 설정 화면 버튼이 이 주소를 엶)

파일은 게임 저장소 `chuiFather/pom-town`의 `python3 tools/store/make_site.py` → `docs/site/town/`에서 만든다. 원본: `docs/privacy-policy.md`·`docs/privacy-policy-en.md`.

## 츄이의 퍼즐놀이 (`/puzzle/`)
- https://chuifather.github.io/puzzle/ — 게임 소개 (영어 `/puzzle/en/`), 처리방침 `/puzzle/privacy/`·`/puzzle/en/privacy/`

파일은 게임 저장소 `chuiFather/pom-merge`의 `python3 tools/store/make_site.py` → `docs/site/puzzle/` (아이콘·대표 그림 사본 포함).

## 츄이 원정대 (`/roguelike/`, 홈에는 아직 안 보임)
- https://chuifather.github.io/roguelike/ — 게임 소개 (영어 `/roguelike/en/`), 처리방침 `/roguelike/privacy/`·`/roguelike/en/privacy/`

파일은 게임 저장소 `chuiFather/pom-Roguelike`의 `python3 tools/store/make_site.py` → `docs/site/roguelike/`.

## 츄이와 길냥이 (`/idle/`, 홈에는 아직 안 보임)
- https://chuifather.github.io/idle/ — 게임 소개 (영어 `/idle/en/`), 처리방침 `/idle/privacy/`·`/idle/en/privacy/`, 뽑기 확률 `/idle/odds/`·`/idle/en/odds/`

파일은 게임 저장소 `chuiFather/pom-idle`의 `python3 tools/store/make_site.py` → `docs/site/idle/` (소개 `index.html`·`en/index.html`도 같이 복사 — 처리방침·확률 페이지가 링크한다).
