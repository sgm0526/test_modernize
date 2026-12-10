# 차이 분석 — 지금 판(Python 3.10 · Django 4.0.10 · Wagtail 2.16.3) → 목표(Python 3.12 · Django 6 · Wagtail 8.1)

근거 표기: **[실행]** 명령 출력 · **[코드]** 파일:줄 · **[문서]** PyPI 메타데이터를 `pip install --dry-run --report`로 조회(2026-12-10) · **[추측]** 확인 못 함. 아무것도 고치지 않았다.

## A. 올리기를 막는 것

| # | 구분 | 막는 것 | 근거 |
|---|---|---|---|
| A1 | 패키지 | Wagtail 8.1.1은 **Python ≥3.11**, **Django ≥5.2**를 요구한다 → 지금 Python 3.10 · Django 4.0은 설치 자체가 안 된다 | [문서] wagtail 8.1.1 `Requires-Python >=3.11`, `Django>=5.2` · requirements/base.txt:1,3 (`Django>=4.0,<4.1`, `wagtail>=2.16,<2.17`) |
| A2 | 패키지 | 설치 목록이 **상한 고정**(`<4.1`, `<2.17`, `<3.2`, `<5.1`, `<1.2`…)이라 `pip install -U`로 안 올라간다. 하나씩 올릴 수 없다(Wagtail 8 ↔ Django ≥5.2 ↔ Python ≥3.11 한 묶음) | requirements/base.txt:1-5, requirements/production.txt(전부) |
| A3 | 패키지 | `django-debug-toolbar>=3.2,<4` → 목표 Django와 맞는 판은 9.x(`django>=5.2`) | [문서] django-debug-toolbar 9.0.0 `django>=5.2` · base.txt:5 |
| A4 | 패키지 | production 전용 목록이 2019~2022 판에 고정: `django-redis==5.2.0`(→ 7.0.0은 `Django>=5.2,<7`), `whitenoise>=5.0,<5.1`, `dj-database-url==0.4.1`, `django-storages<1.9`, `boto3==1.9.189`, `google-cloud-storage==1.20.0`, `elasticsearch==5.5.3`, `psycopg2>=2.7,<3.0`, `uwsgi<2.1` | requirements/production.txt · [문서] django-redis 7.0.0 · dj-database-url 3.1.2(`django>=4.2`) · whitenoise 6.12.0 |
| A5 | 패키지 | `wagtailfontawesome>=1.1.3,<1.2` → 설치 가능한 최신은 1.2.1이지만 Wagtail 8 지원 여부 미확인. 이 패키지는 head.html이 `{% load wagtailfontawesome %}`로 직접 쓴다 | base.txt:4 · templates/includes/head.html:30-31 · [추측] 8.x에서 동작 여부 |
| A6 | 패키지 | 검색 백엔드 `elasticsearch5`는 Wagtail 5.x에서 삭제됨 → production.py의 ES5 설정이 깨진다(개발 판은 database 백엔드라 무관) | settings/production.py:54 · [추측] 삭제 시점 |
| A7 | 마이그레이션 | 앱 마이그레이션 8개가 `wagtail.core.blocks.*`(170회)·`wagtail.core.fields`(8)를 import — 새 Wagtail에는 `wagtail.core` 패키지가 없다 → 마이그레이션 로드 단계에서 ImportError | `bakerydemo/{base,blog,breads,locations}/migrations/0001_initial.py`, `…0002/0003_auto_20170329_0055.py` (grep 결과) |
| A8 | 코드 | `wagtail.core.*` import 전부: `urls.py:9`(`wagtail.core.urls`), `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9,11`, `base/models.py:16-17`, `search/views.py:5`, `navigation_tags.py:3`, `blocks.py:3`, `load_initial_data.py:8`, settings `INSTALLED_APPS 'wagtail.core'`(base.py:60) | grep 결과 |
| A9 | 코드 | `wagtail.admin.edit_handlers`(blog:13, breads:7, locations:10, base:8) · `wagtail.images.edit_handlers.ImageChooserPanel`(×4 파일, 사용 18곳) · `StreamFieldPanel`(10곳) → 새 판에서는 `wagtail.admin.panels` · `FieldPanel`로 통합 | grep 결과 · [추측] 정확한 제거 판 |
| A10 | 코드 | `StreamField(…)` 선언 8곳이 블록을 직접 넘기는 옛 꼴(`use_json_field` 없음) → 새 판은 JSON 저장이 기본이라 **DB 열 변환 마이그레이션**이 필요 | blog:70 · breads:101 · locations:142 · base:124,174,306,350 |
| A11 | 코드 | `wagtail.contrib.modeladmin` → 새 판에서는 별도 패키지(wagtail-modeladmin)로 분리 | settings/base.py:57 · base/wagtail_hooks.py:1-2 · [추측] 정확한 시점 |
| A12 | 설정 | `USE_L10N`은 Django 5.0에서 제거됨(설정이 있어도 무시/경고) | settings/base.py:152 · [추측] |
| A13 | 설정 | `settings/base.py`의 `DEBUG=True`·하드코딩 `SECRET_KEY`·`ALLOWED_HOSTS=[]` | base.py:23-28 (올리기를 막지는 않으나 보안 문제로 별도) |

## B. 올리면 깨질 수 있는 기능(체크리스트 기능별)

| 기능 | 위험 | 근거 |
|---|---|---|
| F-NAV-002 ☰ 메뉴 | 낮음(서버 판과 무관) — 단, bootstrap 3 JS는 **jQuery 1.12**에 묶여 있다. 목표에서도 JS 파일을 그대로 두면 돌아가지만, 지원 끝난 JS를 두는 것은 보안 문제 | templates/base.html:42-43 · 수동 확인 필요 |
| F-BLOG-002/003 태그 | 중간 — `taggit`/`modelcluster` 상한이 함께 올라가면 `ClusterTaggableManager`·`RoutablePageMixin.route` 동작이 바뀔 수 있다 | blog/models.py `tag_archive` · 마이그레이션 `wagtail.contrib.routable_page` 1곳 |
| F-LOC-003 영업 상태 | 낮음 — 순수 `datetime` 코드. 단 Django 5 이후 `USE_TZ` 경고 가능 | locations/models.py:155-168 |
| F-SEARCH-001/005 검색 | **높음** — `Query.get`/`add_hit`, `BlogPage.objects.live().search()`는 검색 API가 바뀐 부분 [추측] | search/views.py:20-33 |
| F-CONTACT-002 문의 | 중간 — 폼 빌더(`AbstractEmailForm`)의 메일·저장 흐름, 감사 화면이 새 판에서도 같은 200인가 | base/models.py:342-367 |
| F-API-001~006 API | **높음** — 응답 키 · 오류 메시지 · `limit` 상한이 판마다 다르다 | api.py:1-17 · [실행] 지금의 메시지 `limit cannot be higher than 20` |
| F-DATA-001/002 데이터 | **높음** — StreamField 열 변환(A10)과 마이그레이션(A7) 중 내용이 손상될 수 있다. 페이지 31·이미지 37 불변이 기준 | [실행] 31 · 37 |
| F-HOME-001/002 홈 | 중간 — `{% image %}` · `richtext`/`pageurl` 태그, `children()` | templates/base/home_page.html |
| F-GALLERY-001 | 낮음~중간 — `Collection`/`Image` 쿼리 | base/templatetags/gallery_tags.py |
| F-SITE-001 사이트맵 | 중간 — `wagtail.contrib.sitemaps`(urls.py:8,17) | [추측] |
| F-SITE-003 파비콘 | 낮음 — DEBUG 의존 | urls.py:28-40 |

## C. 보안(기존 문제 — 올리기와 함께 다루는 것)

| # | 문제 | 근거 |
|---|---|---|
| C1 | 알려진 취약점이 걸린 의존성(Pillow 등) | [문서] 1부 교안 「설치된 판에 100건 넘게」 — 이 PC에서 직접 `pip-audit`를 돌려 확인하지는 않았다 **[추측]** |
| C2 | 하드코딩 `SECRET_KEY`(공개 데모 키) | settings/base.py:23 |
| C3 | 하드코딩 Google Maps API 키 `AIzaSy…`(공개 데모 키, 주석에 "don't use our demo key in production") | settings/base.py:176 |
| C4 | `DEBUG=True`가 기본, `ALLOWED_HOSTS=['*']`(dev/production 기본값) | base.py:26 · dev.py:10 · production.py:29 |
| C5 | `debug_toolbar`가 `urls.py`에서 **조건 없이** import·등록됨(운영에서도) | urls.py:5,24 |
| C6 | `docker-compose.yml`·`.travis.yml`의 `changeme` 비밀번호 | docker-compose.yml |

## D. 영향 요약

- 코드: `*.py` 11개 안팎, 템플릿 변경은 적음(태그 라이브러리 로드 이름 확인) — 가장 큰 일은 **마이그레이션 8개 import 교정 + StreamField 변환**.
- 판 올리기는 **세 개를 한 번에**(Python 3.12 + Django 6 + Wagtail 8.1) — Wagtail 8.1.1이 `Django>=5.2`, `Python>=3.11`을 동시에 요구한다. 중간 판(Wagtail 5·6·7)을 거치는 길은 막힐 때의 후퇴 경로로만 쓴다.
