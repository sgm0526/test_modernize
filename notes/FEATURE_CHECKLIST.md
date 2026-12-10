# FEATURE_CHECKLIST — bakerydemo(2022-04-11, 태그 legacy-start) 기능 체크리스트

> 이 문서는 **기능 명세**다. 테스트·테스트 데이터·소스는 이 단계에서 만들지 않는다(4부에서 확장).
> 근거 표기: **[확인]** = 2026-12-10에 원본(.venv, Wagtail 2.16.3)을 실제로 돌려 본 결과 · **[코드]** = 파일:줄을 읽은 결과 · **[추측]** = 실행으로 확인하지 못함 · **[버그의심]** = 원본의 동작이 의도와 달라 보임(지키되 표시만).
> 범위: 유저 화면 + 외부 연동 API(`/api/v2/`). 관리 화면 `/admin/`·`/django-admin/`은 범위 밖(F-SITE-004에서 "범위 밖임"만 고정).

## 0. 규약(요약 — 정본은 CLAUDE.md)

- 기능 ID `F-{DOMAIN}-{NNN}` · 테스트 ID `T-{DOMAIN}-{NNN}-{TYPE}-{NNN}` (대문자 + 3자리). 삭제한 ID는 재사용하지 않는다.
- DOMAIN: `NAV` 메뉴·공통 틀 · `HOME` 홈 · `BLOG` 블로그 · `BREAD` 빵 · `LOC` 매장 · `SEARCH` 검색 · `CONTACT` 문의 · `GALLERY` 갤러리 · `PAGE` 일반 페이지·오류 · `API` 외부 연동 API · `SITE` 사이트 공통(사이트맵·푸터·파비콘) · `DATA` 데이터 정합성
- TYPE: `FUNC` 기능 동작 · `INT` 화면·기능 간 연계 · `REG` 원본(현재) 동작을 그대로 고정하는 특성 테스트 · `PERF` 성능(이번 범위에서는 쓰지 않음)
- 커버리지 분류: **정상 · 경계 · 직전 · 직후 · 비정상 · 누락 · 권한 · 상태** (아래 각 기능에서 해당하는 것만 쓴다. 해당 없음은 "해당 없음 — 이유")
- 사용자 역할은 둘뿐이다: **방문자**(비로그인 유저)와 **외부 시스템**(API 호출자). 로그인 유저 화면은 없다([확인]: `/django-admin/` → 302 로그인).

## 1. 공통 데이터 구축 흐름(모든 기능이 따른다)

```
초기 상태 설정  → 사전 데이터 생성        → 입력 데이터 구성     → 기대 결과 정의
(빈 테스트 DB,    (Factory: 페이지 트리,     (GET URL·폼 값·쿼리    (원본이 실제로 낸 값 =
 시각 고정,        이미지, 태그, 매장·시간)   문자열을 표로 선언)     tests/expected/ 에 기록)
 Site 호스트)
```

| 공통 데이터 | 만드는 곳(향후) | 쓰는 기능 | 의존 |
|---|---|---|---|
| `site_tree` — Root > HomePage(+Site 127.0.0.1:8000) | fixture `site_tree` | 전부 | 없음 |
| `menu_pages` — 홈 아래 Breads·Locations·Blog·Gallery·Contact Us·About(`show_in_menus=True`) | factory `menu_pages` | NAV·HOME·SITE | site_tree |
| `blog_set` — BlogIndex + 글 6(제목·날짜·태그·저자는 아래 표) | factory `blog_set` | BLOG·SEARCH·API·HOME | menu_pages, 이미지, 사람 |
| `bread_set` — BreadsIndex + 빵 11(원산지·종류) | factory `bread_set(n)` | BREAD·SEARCH·API·HOME | menu_pages |
| `location_set` — LocationsIndex + 매장 6 + 요일별 영업시간 | factory `location_set` | LOC·SEARCH·API | menu_pages |
| `contact_form` — FormPage + 필드 5 + 수신 주소 | factory `contact_form` | CONTACT | menu_pages |
| `images(n)` — 이미지 + Collection | factory `images` | GALLERY·API·HOME | 없음 |
| `frozen_clock(요일, 시각)` | fixture | LOC-003·004 | 없음 |

원본 예제 데이터(= 기대값의 기준): 페이지 31(Root 1 · HomePage 1 · BreadsIndex 1 · 빵 11 · LocationsIndex 1 · 매장 6 · BlogIndex 1 · 글 6 · Form 1 · Gallery 1 · Standard 1) · 이미지 37 · 문서 0 [확인].

블로그 글 6(날짜 내림차순 = 목록 순서) [확인]:

| # | 제목 | 날짜 | 태그 |
|---|---|---|---|
| 1 | The Great Icelandic Baking Show | 2019-03-21 | grain, fermentation |
| 2 | Desserts with Benefits | 2019-02-24 | dessert |
| 3 | Bread and Circuses | 2019-02-14 | yeast, fire |
| 4 | The Joy of (Baking) Soda | 2019-02-08 | grain, soda, yeast |
| 5 | The Greatest Thing Since Sliced Bread | 2019-02-02 | sandwich, baking |
| 6 | Tracking Wild Yeast | 2019-01-12 | yeast, fermentation |

## 2. 기능 목록(요약표)

| 기능 ID | 기능명 | 화면 / 진입점 | 역할 | 연계 |
|---|---|---|---|---|
| F-NAV-001 | 상단 메뉴로 모든 화면에 간다 | 전 화면 헤더 | 방문자 | HOME·BLOG·… 전부 |
| F-NAV-002 | 좁은 화면에서 ☰ 단추로 메뉴를 연다 | 전 화면 헤더 | 방문자 | jQuery·bootstrap.js 의존 |
| F-NAV-003 | 빵 부스러기 경로를 본다 | 홈 아래 모든 화면 | 방문자 | 페이지 트리 |
| F-NAV-004 | 헤더 검색 상자로 검색한다 | 전 화면 헤더 | 방문자 | F-SEARCH-001 |
| F-HOME-001 | 홈 첫 화면(제목·소개·CTA) | `/` | 방문자 | |
| F-HOME-002 | 홈의 추천 구역 셋(빵 4 · 블로그 3 · 매장 6 이내) | `/` | 방문자 | BREAD·BLOG·LOC |
| F-BLOG-001 | 블로그 글 목록(최신순) | `/blog/` | 방문자 | |
| F-BLOG-002 | 태그를 누르면 그 태그의 글만 남는다 | `/blog/tags/<slug>/` | 방문자 | F-BLOG-001 |
| F-BLOG-003 | 없는 태그는 목록으로 돌려보내고 알린다 | `/blog/tags/<없는 것>/` | 방문자 | |
| F-BLOG-004 | 글 상세(제목·저자·태그·날짜·본문) | `/blog/<slug>/` | 방문자 | F-BLOG-002 |
| F-BREAD-001 | 빵 목록(최신 게시순) | `/breads/` | 방문자 | |
| F-BREAD-002 | 빵 목록 쪽 나누기(12개씩) | `/breads/?page=N` | 방문자 | |
| F-BREAD-003 | 빵 상세 — 원산지·종류 | `/breads/<slug>/` | 방문자 | |
| F-LOC-001 | 매장 목록(이름순) | `/locations/` | 방문자 | |
| F-LOC-002 | 매장 상세 — 주소·영업시간 표 | `/locations/<slug>/` | 방문자 | |
| F-LOC-003 | 영업 상태 문구(열림/닫힘) | `/locations/<slug>/` | 방문자 | 현재 시각 의존 |
| F-LOC-004 | 매장 상세의 지도 좌표 | `/locations/<slug>/` | 방문자 | 외부 Google Maps |
| F-SEARCH-001 | 검색하면 맞는 글·빵·매장이 나온다 | `/search/?q=` | 방문자 | BLOG·BREAD·LOC |
| F-SEARCH-002 | 검색어가 없으면 안내 문구 | `/search/` | 방문자 | |
| F-SEARCH-003 | 결과가 없으면 「No results found」 | `/search/?q=<없는 말>` | 방문자 | |
| F-SEARCH-004 | 검색 결과 쪽 나누기(10개씩, 잘못된 쪽 보정) | `/search/?q=&page=` | 방문자 | |
| F-SEARCH-005 | 검색어와 조회 횟수가 기록된다 | `/search/?q=` | 시스템 | DATA |
| F-CONTACT-001 | 문의 폼을 본다(필드 5) | `/contact-us/` | 방문자 | |
| F-CONTACT-002 | 문의를 보내면 감사 화면 + 저장 + 메일 | `/contact-us/` POST | 방문자 | DATA |
| F-CONTACT-003 | 잘못된 입력은 오류를 보이고 저장하지 않는다 | `/contact-us/` POST | 방문자 | |
| F-GALLERY-001 | 갤러리 — Collection의 이미지를 보여 준다 | `/gallery/` | 방문자 | 이미지 |
| F-PAGE-001 | 일반 페이지(About) | `/about/` | 방문자 | |
| F-PAGE-002 | 없는 주소는 404 화면 | 임의 URL | 방문자 | |
| F-API-001 | 페이지 목록 JSON | `/api/v2/pages/` | 외부 시스템 | DATA |
| F-API-002 | 페이지 종류·검색·정렬·개수 | `/api/v2/pages/?…` | 외부 시스템 | |
| F-API-003 | 페이지 하나 | `/api/v2/pages/<id>/` | 외부 시스템 | |
| F-API-004 | 이미지 목록 JSON | `/api/v2/images/` | 외부 시스템 | |
| F-API-005 | 문서 목록 JSON | `/api/v2/documents/` | 외부 시스템 | |
| F-API-006 | 잘못된 요청은 400/404 + 메시지 | `/api/v2/…` | 외부 시스템 | |
| F-SITE-001 | 사이트맵 | `/sitemap.xml` | 방문자·검색엔진 | |
| F-SITE-002 | 푸터(링크·저작권 문구) | 전 화면 | 방문자 | |
| F-SITE-003 | 파비콘 주소 이동 | `/favicon.ico` | 방문자 | |
| F-SITE-004 | 관리 화면은 로그인 없이 못 본다(범위 밖 고정) | `/django-admin/` | 방문자 | 권한 |
| F-DATA-001 | 예제 데이터의 페이지 수와 종류별 수 | DB | 시스템 | |
| F-DATA-002 | 이미지 수 | DB | 시스템 | |
| F-DATA-003 | 마이그레이션이 끝까지 적용되고 Django 점검이 통과 | DB 스키마 | 시스템 | |

## 3. 기능별 상세

각 기능: **목적 · 사전 조건 · 입력 · 행동 · 기대 결과 · 데이터(종류·구조·제약) · 커버리지(실제 입력→기대 + 선정 근거)**.
기대 결과의 값은 모두 원본이 낸 값이며 테스트에서도 "옳은 값"이 아니라 "지금 값"이다.

### NAV — 메뉴·공통 틀

**F-NAV-001 상단 메뉴로 모든 화면에 간다**
- 목적: 방문자가 메뉴만으로 주요 화면 여섯에 도달한다. 사전: `menu_pages`. 입력: 임의의 화면 GET. 행동: 헤더의 메뉴 링크를 읽는다.
- 기대: 링크 6개가 이 순서로 — Breads `/breads/` · Locations `/locations/` · Blog `/blog/` · Gallery `/gallery/` · Contact Us `/contact-us/` · About `/about/` [확인]. 현재 화면이 속한 항목에 `active` 클래스.
- 데이터: 홈의 자식 페이지 6개, `show_in_menus=True`, live. 제약: 메뉴 순서 = 페이지 트리 순서.
- 커버리지: 정상(`/`에서 6개) · 상태(Blog 글 화면 `/blog/…`에서 Blog가 active) · 상태(`show_in_menus=False` 페이지는 메뉴에 없음) · 비정상(unpublish한 메뉴 페이지는 사라짐). 선정 근거: 메뉴는 `top_menu` 태그([코드] navigation_tags.py:46-61)가 `live().in_menu()`로 만든다 — 두 필터가 각각 깨질 수 있다. 경계 해당 없음 — 메뉴 개수 상한이 코드에 없다.
- 하위 메뉴: `show_dropdown`(자식이 메뉴에 있으면 드롭다운)은 예제 데이터에 해당 사례가 없다 [확인: 6개 모두 `role="menuitem"` 평 링크] → 코드만 있고 실행 확인 못 함 **[추측]**.

**F-NAV-002 좁은 화면에서 ☰ 단추로 메뉴를 연다**
- 목적: 모바일 폭에서 메뉴를 접고 연다. 사전: 헤더에 `button.navbar-toggle[data-toggle=collapse][data-target=#main-navigation]` 와 `#main-navigation.collapse`. 행동: 단추 클릭.
- 기대: 클릭 전 `#main-navigation`은 접힘(`collapse`), 클릭 후 `in` 클래스가 붙어 펼쳐진다. 이 동작은 **서버가 아니라 브라우저의 jQuery 1.12.4 + bootstrap.js 3.3.7** 이 낸다 [코드: base.html:42-43, header.html:8].
- 커버리지: 정상(마크업 계약: 단추의 `data-target`이 실제 `id`와 일치) · 상태(JS를 새 판으로 바꿔도 접힘↔펼침 전환) . 선정 근거: 목표 판에서 이 동작이 가장 깨지기 쉽다(1부 「지원 끝난 프런트」).
- **테스트 가능성**: Django 테스트 클라이언트로는 JS 동작을 못 본다. 서버 쪽은 마크업 계약만 검증(T-…-FUNC), 실제 펼침은 브라우저 수동 확인 + (가능하면) Playwright 한 건. 이 단계에서는 **수동 확인 항목**으로 표시한다.

**F-NAV-003 빵 부스러기 경로를 본다**
- 입력: `/breads/anpan/` → 기대: `Home › Breads › Anpan` [확인: 본문 텍스트 "Home Breads Anpan"]. 홈(`depth<=2`)에서는 나오지 않는다 [코드: navigation_tags.py:77-80].
- 커버리지: 정상(깊이 3) · 경계(홈 depth 2 → 없음) · 직후(깊이 4 이상 페이지는 예제에 없음 — **[추측]**).

**F-NAV-004 헤더 검색 상자**
- 입력: 폼 `action="/search"` `method=get` `name=q`. 기대: 전 화면 헤더에 있고 제출하면 `/search?q=…`. **[버그의심]** action이 `/search`(끝 슬래시 없음)라 `/search/`로 한 번 더 이동한다 — 지키되 표시. 커버리지: 정상 · 누락(빈 q).

### HOME

**F-HOME-001 홈 첫 화면** — `/` 200, `<title>`·h1 = "Welcome to the Wagtail Bakery!" [확인], 소개문 "A sample site designed to demonstrate the capabilities of the Wagtail Content Management System." CTA 문구 "Learn more about Wagtail" [확인]. CTA 링크가 페이지를 가리키면 `pageurl`, 아니면 글자만 [코드: home_page.html:15-21]. 커버리지: 정상 · 누락(`hero_cta_link` 없음 → 링크 없이 글자) · 누락(`image` 없음 → ? **[추측]** 템플릿이 `{% image page.image %}`를 바로 써 오류 가능).

**F-HOME-002 추천 구역 셋**
- 기대: 구역 제목 "Breads" · "Locations" · "Blog"(DB의 `featured_section_N_title`) [확인]. 빵 구역에 "Anadama Anpan Appam Arepa"(4개만) [확인]. 개수 상한: 구역 1 `slice:"4"`, 구역 2 `slice:"3"`, 구역 3 `slice:"6"` [코드: home_page.html:43,83,108].
- 커버리지: 경계(자식 정확히 4 / 5 → 4개만) · 직전(3) · 직후(5) · 누락(구역 FK 없음 → 구역 숨김) · 상태(자식이 unpublish → 빠짐).

### BLOG

**F-BLOG-001 글 목록(최신순)** — `/blog/` 제목 순서 = 위 표 #1~#6 [확인]. 정렬 키 `-date_published` [코드: blog/models.py get_context]. 커버리지: 정상(6개 순서) · 경계(같은 날짜 2글 — 순서 **[추측]** 미정) · 누락(`date_published` NULL — DB 정렬상 위치 **[추측]**) · 상태(unpublish 글 제외).

**F-BLOG-002 태그 필터** — `/blog/tags/yeast/` → "Tracking Wild Yeast · Bread and Circuses · The Joy of (Baking) Soda" 세 글만 [확인]. 순서 주의: 태그 화면은 `get_posts()`(정렬 지정 없음)라 **목록과 순서가 다르다 [확인: Tracking Wild Yeast가 맨 위 = 날짜 오름차순처럼 보임] [버그의심]** — 목록(내림차순)과 태그 화면(트리 순서)의 정렬이 다른 것을 지킨다. 목록 화면의 태그 단추 8개: baking, dessert, fermentation, fire, grain, sandwich, soda, yeast [확인]. 커버리지: 정상(yeast→3) · 정상(글 1개짜리 dessert→1) · 정상(grain→2) · 비정상(없는 태그 → F-BLOG-003).

**F-BLOG-003 없는 태그** — `/blog/tags/nope/` → 302 `/blog/` [확인] + 안내 메시지 `There are no blog posts tagged with "nope"` [코드]. `/blog/tags/`(태그 없음)는 안내 없이 302 [코드: `if tag:`]. 커버리지: 비정상 · 누락(`tags/`) · 경계(한 글자 slug) · 상태(메시지는 한 번 보이고 사라짐 — **[추측]**).

**F-BLOG-004 글 상세** — 제목·부제·날짜·저자 이름(예: "Tracking Wild Yeast"의 저자 Roberta Johnson)·태그 링크가 보인다. 태그 링크 주소는 `/blog/tags/<slug>`(끝 슬래시 없음) [코드: get_tags] **[버그의심]**: 슬래시 없이 눌러도 `APPEND_SLASH`로 이동한다. 커버리지: 정상 · 다중 저자(The Joy of (Baking) Soda: 2명) · 누락(태그 없는 글, 이미지 없는 글 **[추측]**).

### BREAD

**F-BREAD-001 빵 목록** — 11개, 정렬 `-first_published_at`. 첫 쪽에 보이는 링크 순서가 제목 알파벳 순이 아님을 지킨다: `/breads/bolani/ · black-bread · bhakri …` [확인]. 커버리지: 정상 · 상태(unpublish 제외).
**F-BREAD-002 쪽 나누기(12/쪽)** — 11개라 예제에서는 1쪽뿐; `?page=2`·`?page=abc` 모두 200 [확인] (범위 밖 → 마지막 쪽, 문자 → 1쪽 [코드]). 커버리지: 경계(11/12/13개) — **데이터 필요: factory로 빵 12·13개** · 직전(12) · 직후(13) · 비정상(`page=abc`, `page=999`, `page=0`, `page=-1`) · 누락(page 없음).
**F-BREAD-003 빵 상세** — Anpan: Origin "Japan", Type "Sweet bun" [확인]. 전체 11개의 (원산지 / 종류) 쌍을 기대값으로 고정: Anadama(United States (New England) / Yeast bread) · Anpan(Japan / Sweet bun) · Appam(India (Kerala), Sri Lanka / Varies widely) · Arepa(South America (Northern) / Cornbread) · Bagel(Polish/Ashkenazi Jewish / Yeast bread) · Baguette(France / Yeast bread) · Bammy(Jamaica / Flatbread) · Bazin(Libya / Unleavened bread) · Bhakri(India, Pakistan / Unleavened Flatbread) · Black bread(Scandinavia / Rye bread) · Bolani(Afghanistan / Flatbread) [확인]. 다중 원산지(Appam, Bhakri)는 한 칸에 줄바꿈 두 값. 커버리지: 정상 · 다대다(원산지 2) · 누락(종류 없음 — null=True 여부 **[추측]**) · 재료 목록은 예제 데이터에 연결된 재료가 0건 [확인] → **재료가 있을 때의 표시는 [추측]**(기능 후보).

### LOC

**F-LOC-001 매장 목록(이름순)** — 순서: Akranes, Hof/Höfn(둘의 정렬 — DB 정렬 의존) , London, New York, Reykjavik, Wellington [확인: URL 6개 akranes · hofn · london · new-york · reykjavik · wellington]. **[확인] 제목과 주소(slug)가 어긋난 데이터**: Hof → `/locations/new-york/` · Vik → `/locations/london/` · Selfoss → `/locations/wellington/` · Höfn → `/locations/hofn/` · Reykjavik → `/locations/reykjavik/` · Akranes → `/locations/akranes/` [버그의심: 예제 데이터의 slug 오류] — 기대값은 실제 출력으로 고정. 커버리지: 정상 · 경계(한글/ö 정렬 — SQLite 정렬 의존 **[추측]**).
**F-LOC-002 매장 상세** — 영업시간 표가 요일마다 `MON : …`~`SUN : …`로 보이고, 쉬는 날은 「Closed」 [확인]. 시간 표시 형식은 Django 기본 `8 a.m.` 꼴 **[추측]**(원본 출력으로 고정). 커버리지: 정상 · 상태(닫는 요일) · 누락(`opening_time` 없음 — Selfoss의 TUES는 시각이 None [확인]) **[버그의심]**: None이면 "Closed"도 시각도 아닌 `-`만 보일 수 있다.
**F-LOC-003 영업 상태 문구** — `is_open()`이 `datetime.now()`(시간대 없는 서버 현지 시각) 요일(`%a`.upper → `MON`, `TUES`가 아니라 `TUE`!)과 시각으로 `get()` [코드: locations/models.py:155-168]. **[버그의심]**: 요일 키가 `%a`(`TUE`·`THU`)인데 DB의 값은 `TUES`·`THUR`로 보이므로 화·목에는 항상 「closed」일 수 있다 — **테스트에서 시각을 고정해 원본 결과를 기록해 고정**하고 [추측] 표시. 문구: 열림 "This location is currently open", 닫힘 "Sorry, this location is currently closed" [확인].
- 커버리지: 경계(열림 시각 정확히 = opening_time, = closing_time — `lte`/`gte`라 둘 다 열림 [코드]) · 직전(opening-1분) · 직후(closing+1분) · 상태(쉬는 날) · 누락(시각 None) · 정상(평일 낮). 선정 근거: 열림 판정은 현재 시각에 의존해 고정하지 않으면 테스트가 불안정하다 → `frozen_clock` fixture 필수.
**F-LOC-004 지도 좌표** — 컨텍스트 `lat`·`long`은 `lat_long`을 `,`로 나눈 값. 예: Reykjavik `64.144018, -21.950953` → long에 **앞 공백이 남는다**(`" -21.950953"`) [코드: models.py:173-174] **[버그의심]**. Google 지도 스크립트는 `settings.GOOGLE_MAP_API_KEY`를 쓴다(외부). 커버리지: 정상 · 경계(공백 있음/없음 두 형식 — Hof `63.9095213,-16.7093877` 공백 없음) · 비정상(음수).

### SEARCH

**F-SEARCH-001** — `?q=bread` 결과 링크 20개(헤더·푸터 링크 포함 `href="/` 수) [확인: 정확한 결과 수는 4부에서 테스트 DB로 고정]. 결과 줄 머리말: 글 "Blog post:", 매장 "Location:", 그 밖(빵) "Bread" — 빵만 콜론이 없다 [코드: search_results.html:21-27] **[버그의심]**. 검색 대상: 블로그(제목+body) · 빵(제목) · 매장(제목+address+body) — DB 검색 백엔드. 커버리지: 정상(bread → 글·빵·매장 섞임) · 대소문자(`BREAD`) · 경계(한 글자 `b`) · 비정상(특수문자 `%`, 따옴표) · 상태(unpublish 제외).
**F-SEARCH-002** — `/search/` → 「You didn’t search for anything!」. 빈 `q=` 도 동일 [확인]. 경계(공백만 `q=%20`)는 **서버 오류 500** [확인][버그의심: Wagtail SQLite 검색 백엔드가 공백 질의에서 `AttributeError`] — 지키되 표시. **검색 결과 화면에는 쪽 이동 링크가 없다**(템플릿에 pagination 없음, `?page=N`은 주소로만 접근) [확인].
**F-SEARCH-003** — `?q=zzzzqq` → 「No results found」 [확인].
**F-SEARCH-004** — 쪽당 10. `page=99` → 마지막 쪽, `page=abc` → 1쪽, 200 [확인]. 커버리지: 경계(10/11개) · 직전 · 직후 · 비정상 — 데이터: 같은 단어를 가진 글 11개 factory.
**F-SEARCH-005** — 검색할 때마다 `Query` 행이 생기고 조회 수가 늘어난다 [코드: search/views.py `add_hit`]. 원본 DB에는 fixture로 chocolate·london·circus 3개가 있다. **이 기능은 읽기 화면이 DB를 쓰는 부작용이다** — 테스트 DB에서만 확인(실제 DB에 검색하지 않는다; 이번 조사에서 실제로 건드려 복구함).

### CONTACT

**F-CONTACT-001** — 필드 5: Subject(text) · Your Name(text) · Your Email(email) · Purpose(select: Comment · Question · Feedback) · Body(textarea), 모두 필수 [확인].
**F-CONTACT-002** — 유효 입력(Subject=Hi, Name=Kim, Email=k@example.com, Purpose=Comment, Body=hello) POST → 200 감사 화면(`thank_you_text`), `FormSubmission` +1, 메일 1통(콘솔 백엔드, 수신 us@example.com) [확인: 서버 로그 `Subject:` 줄]. 연계: DB 저장 + 메일 + 화면(INT). **[버그의심]** 감사 화면과 폼 화면이 같은 URL·같은 200이다(리다이렉트 없음 → 새로 고침하면 중복 전송) — 지키되 표시.
**F-CONTACT-003** — 필수 누락 → 같은 폼을 다시 보이고(200) 저장 0건 · 메일 0통 [확인]. **[버그의심][확인]** 템플릿이 `form.subject.errors`만 그려서 「This field is required.」는 **Subject가 비었을 때만** 보인다 — 이름 · 이메일 · 목적 · 본문이 비어도 오류 문구가 없다(form_page.html:27-33). 이메일 형식 오류 `bad` → 오류 **[확인: 빈 값과 함께 보냈을 때 오류가 보임; 이메일만의 오류 문구는 [추측]]**. Purpose에 목록 밖의 값 `Other` → 저장 0건 [확인]. CSRF 토큰 없음 → 403 [확인](CSRF 검사를 켠 클라이언트). 커버리지: 경계(Subject 길이 255/256 — 필드 max_length **[추측]**) · 누락(5개 각각) · 비정상(이메일, 목록 밖 값) · 권한(CSRF).

### GALLERY / PAGE

**F-GALLERY-001** — `/gallery/` 제목 Gallery, 소개 "Some of our best-baked images, from around the world." 이미지 캡션 순서: Breads 1~6, Yeast, Bedouins, Ølandshvedebrød, Soda Bread, Sandwich Bread (이미지 11개) [확인]. 선택한 Collection의 이미지만 보임(`gallery_tags`) [코드]. 커버리지: 정상 · 누락(collection 없음 **[추측]**) · 상태(Collection이 비어 있음).
**F-PAGE-001** — `/about/` 200, 제목 About, 본문 "Welcome to the Wagtail Demo Site!…" [확인].
**F-PAGE-002** — `/nonexistent/` → 404 (`404.html`) [확인]. `DEBUG=True`에서는 `/test404/` · `/test500/` 도 열림 — `/test404/`는 200으로 응답 [확인] **[버그의심]**(상태코드 200인 404 화면; 개발용).

### API (외부 시스템)

공통: 응답은 JSON, 최상위 `meta.total_count` + `items[]`. 절대 주소는 **Site 레코드의 호스트:포트**(`127.0.0.1:8000`)로 만들어진다(서버를 8040으로 켜도 `http://127.0.0.1:8000/…`) [확인] — 목표 판에서도 같아야 한다.
**F-API-001** `/api/v2/pages/` → `total_count` 30, 항목 키 `id · meta{type, detail_url, html_url, slug, first_published_at, locale} · title` [확인]. 첫 항목 id 60 `base.HomePage` "Welcome to the Wagtail Bakery!" 다음 3 `breads.BreadsIndexPage`, 34 Anadama, 35 Anpan, 36 Appam [확인]. (Root 페이지는 제외 — 31 vs 30.)
**F-API-002** `?type=breads.BreadPage` → 11 · `?type=base.HomePage` → 1 · `?search=bread` → 6 · `?order=title&limit=3` 첫 항목 `base.StandardPage`(id 76, About) [확인]. 커버리지: 경계(`limit=20` 허용 / `limit=21` → 400) · 직전·직후 · 비정상.
**F-API-003** `/api/v2/pages/34/` → 상세(자기 `id`·`meta`·`title` 이상 필드) [확인 일부].
**F-API-004** `/api/v2/images/?limit=1` → `total_count` 37, 항목 `{id 8, meta{type, detail_url, tags, download_url}, title "Roberta Johnson"}` [확인].
**F-API-005** `/api/v2/documents/` → `total_count` 0, `items: []` [확인].
**F-API-006** `limit=1000` → 400 `{"message": "limit cannot be higher than 20"}` · `fields=tags`(블로그에서도) → 400 `{"message": "unknown fields: tags"}` · `/api/v2/pages/9999/` → 404 `{"message": "No Page matches the given query."}` [확인]. **주의**: Wagtail 새 판에서는 메시지 문구·필드 허용 범위가 바뀔 수 있다 → 달라지면 "기대값을 고치지 않고" 결정 기록(decisions.md).

### SITE / DATA

**F-SITE-001** `/sitemap.xml` 200, `<url>` 30개 [확인]. **F-SITE-002** 푸터에 GitHub 링크(`https://github.com/wagtail/wagtail`)와 "Copyright The Wagtail Bakery, 2019. All rights reserved." + 인용문 "If you read a lot you're well read / If you eat a lot you're well bread." [확인] — FooterText 스니펫 사용(`get_footer_text`). **F-SITE-003** `/favicon.ico` → 302 `/static/img/bread-favicon.ico`(DEBUG일 때만) [확인]. **F-SITE-004** `/django-admin/` → 302 로그인 · `/admin/login/` 200 [확인] — 범위 밖이므로 "로그인 없이 못 본다"만 고정.
**F-DATA-001** 페이지 31(종류별은 1절) · **F-DATA-002** 이미지 37 · **F-DATA-003** 마이그레이션이 빈 테스트 DB에 끝까지 적용되고 `manage.py check`가 오류 없이 끝난다 [확인]. 참고: 원본에서도 `makemigrations --check`는 **미반영 변경 1건**(`blog/migrations/0004_alter_blogpagetag_tag` — taggit 판 차이) [확인] — 올린 뒤 새 마이그레이션이 생기는지는 로드맵 확인 항목이다.

## 4. 연계 동작·데이터 정합성

| 연계 | 근거 | 상태 |
|---|---|---|
| 페이지 트리 → 메뉴·빵 부스러기·사이트맵·API 목록이 모두 같은 live 페이지 집합을 쓴다 | navigation_tags.py · Wagtail | 사이트맵 30 = API 30 [확인] |
| 홈 추천 구역 ↔ 빵·블로그·매장 index의 `children()` | home_page.html · 각 models.py | [코드] |
| 블로그 태그: 글 상세 태그 링크 ↔ 태그 화면 ↔ 목록의 태그 단추 | blog/models.py | 슬래시 없는 링크·정렬 차이 [버그의심] |
| 검색 ↔ 검색 기록(Query) ↔ 조회수 | search/views.py | F-SEARCH-005 |
| 문의 ↔ FormSubmission ↔ 메일 | wagtail forms | [확인] 2건 저장·메일 2통(조사 중 발생, 복구함) |
| API `html_url` ↔ 실제 화면 URL | Site 레코드(8000) | 서버 포트와 다름 [확인] |
| 이미지 ↔ 갤러리 Collection ↔ API 이미지 목록 | gallery_tags · images API | 이미지 11 ⊂ 37 |

## 5. 알려진 의심 동작 요약(고치지 않고 고정한다)

1. 태그 화면 정렬이 목록과 다르다(F-BLOG-002) 2. 태그 링크에 끝 슬래시가 없다(F-BLOG-004) 3. 검색 결과 「Bread」만 콜론이 없다(F-SEARCH-001) 4. `is_open` 요일 키(`%a`)와 DB 요일 값(`TUES`·`THUR`) 불일치 가능(F-LOC-003) 5. 지도 long 값 앞 공백(F-LOC-004) 6. 헤더 검색 폼 action `/search`(F-NAV-004) 7. 문의 감사 화면이 POST 응답 그대로(F-CONTACT-002) 8. 시간대 없는 `datetime.now()`(F-LOC-003) 9. 소스에 하드코딩된 `SECRET_KEY`·Google Maps API 키(settings/base.py:23,176) — 보안 문제 목록에서 다룬다.

## 6. 확장 계획(향후, 이 단계에서는 하지 않는다)

- Fixture: `site_tree` · `frozen_clock` · `client`. Factory: 페이지 트리·이미지·태그·매장 시간. 모두 `tests/` 공통 모듈 하나에 둔다.
- 기능마다 테스트 표(ID · 입력 · 기대 · 분류)를 파라미터로 선언하고 한 실행 흐름으로 돌린다(unittest `subTest`/`parameterized`).
- 기능–코드–테스트 매핑은 `harness/mapping.json` 한 파일로 관리하고, `git diff`가 닿은 파일에서 기능을 거쳐 테스트를 고른다.
- 이 체크리스트의 기능 ID가 매핑·테스트 ID의 원천이다. ID 형식 위반·중복·끊어진 참조는 하네스가 자동으로 막는다.

## 7. 최종 검토

| 검토 | 결과 |
|---|---|
| 요청 8줄(메뉴 · 블로그 · 빵 · 매장 · 검색 · 문의 · API · 데이터)이 모두 기능 ID로 덮였나 | 예 — NAV · BLOG · BREAD · LOC · SEARCH · CONTACT · API · DATA |
| 요청에 없던 기능을 더했나 | 예 — HOME · GALLERY · PAGE · SITE · 빵 부스러기 · 쪽 나누기 · 검색 기록 |
| ID 중복·형식 위반 | 없음(하네스 `check.py ids`가 자동 검사 — 3부) |
| 데이터 구축 가능성 | 모두 factory로 만들 수 있음. 단 F-BREAD-002 · F-SEARCH-004는 예제보다 많은 데이터가 필요(factory로 생성) |
| 확인하지 못해 **[추측]**으로 남긴 것 | 드롭다운 메뉴(예제에 사례 없음) · 정렬 동률 · 시각 표시 형식 · 재료 표시 — 나머지는 테스트 작성 때 원본 출력으로 확정함 |
