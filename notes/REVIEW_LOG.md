# REVIEW_LOG — 단계별 리뷰(누적, 지우지 않고 아래에 더한다)

양식은 notes/ROADMAP.md 6절.

## 단계 1 — 새 가상환경과 판 묶음 (2026-12-10)

### 작업 전 분석
- 변경 예정: `requirements/base.txt` · `requirements/production.txt`, 새 `.venv312`. 앱 코드 변경 없음.
- `check.py select --base step-1-start --explain`: `requirements/*`는 「확정 불가 → 전체 회귀」 패턴. 앱 코드가 그대로이고 `.venv312`에서는 아직 앱이 import 되지 않으므로 이 단계의 직접 확인은 `pip check`와 원본 불변 확인으로 한다.

### 작업 내용
| 작업 | 바꾼 파일 | 변경 사유(문제 ID · 근거) |
|---|---|---|
| `.venv312` 생성(키트 Python 3.12.16) | (git 무시) | P1 |
| 목표 판으로 핀 갱신: Django 6.0~6.1, Wagtail 8.1, wagtailfontawesome 1.2, debug-toolbar 9, dotenv 1.4.2 | requirements/base.txt | P1 — gap A1·A2·A3·A5. `pip install --dry-run`으로 해결 가능성을 먼저 확인 |
| production 핀 갱신 · `elasticsearch` · `aws-requests-auth` · `botocore` 제거 | requirements/production.txt | P1·P4 — gap A4·A6. decisions.md 기록 |

### 테스트 실행 현황
| 시점 | 실행 | 통과 | 실패 | 미실행 | 명령 |
|---|---|---|---|---|---|
| 단계 끝 | 하네스 점검 3종 | 3 | 0 | 0 | `check.py ids` · `standards` · `expected` |
| 앱 테스트 | 해당 없음 | — | — | — | `.venv312`에서 앱이 아직 import 되지 않는 단계(정상) |

### Git diff
`git diff --stat step-1-start`: requirements 2개 + decisions.md. 범위 밖 변경 없음 · tests/ · tests/expected/ 변경 없음.

### 기능 보존
앱 코드가 바뀌지 않았으므로 원본 `.venv`에서 기능 보존 상태 그대로(마지막 전체 회귀: 통과 136 · 실패 0).

### 잔여 위험 · 결정
- production 전용 `uwsgi` · `psycopg2` 핀은 **설치하지 않았다**(빌드 도구가 필요할 수 있음 — 추측). 나머지 production 핀은 `pip install --dry-run`으로 해결을 확인했다.
- `wagtailfontawesome 1.2.1`이 Wagtail 8.1에서 동작하는지는 아직 모른다(추측) — 단계 2의 `manage.py check`가 알려 준다.
- decisions.md 항목 2개(ES 핀 제거 · 목표 판 범위).

### 완료 조건
| 조건 | 충족 | 근거 |
|---|---|---|
| `pip check` 충돌 0 | 예 | `No broken requirements found.` |
| Python 3.12 · Wagtail 8.1.x · Django 6.x | 예 | `Python 3.12.16` · wagtail 8.1.1 · Django 6.1.4 |
| `.venv`의 패키지 목록이 lock-2022와 동일 | 예 | 작업 전후 `kituv.py pip list -p .venv` diff 없음(39줄) |
| `git status`에 `.venv312` 없음 | 예 | 무시됨 |
다음 단계 진입 가능: **예**

> **정정(단계 1 리뷰 후)**: 위 단계 1의 `check.py select --explain`은 `requirements/*`를 「영향 없음」으로 잘못 판정했다 — `mapping.json`의 무시 패턴 `*.txt`가 전체 회귀 패턴보다 먼저 걸렸기 때문이다(하네스 버그). `*.txt`를 무시 목록에서 빼 고쳤고, 이제 `requirements/*` 변경은 「확정 불가 → 전체 회귀」로 나온다. 단계 1의 결론(앱 코드 무변경 · pip check 통과)은 그대로다.

## 단계 2 — 옛 import · 설정 교정 (2026-12-10)

### 작업 전 분석
- 변경 예정: 앱 코드 11개 파일의 import · 패널 · 설정 · `urls.py` · `head.html` · `production.py`. 마이그레이션 파일은 단계 3.
- `check.py select --base step-2-start --explain`: 설정 · urls · 관리 명령 · 공통 부품(`tests/support`) 변경이 「확정 불가 → **전체 회귀**」 → 선별 실행으로 줄일 수 없다(영향 파일 42 · 영향 기능 41/41). 직접 확인은 `manage.py check`와 P2 grep으로 한다.

### 작업 내용
| 작업 | 바꾼 파일 | 변경 사유 |
|---|---|---|
| `wagtail.core.*` → `wagtail.*` (models · fields · blocks · urls) | urls.py · base/{models,blocks}.py · blog/ breads/ locations/models.py · search/views.py · navigation_tags.py · load_initial_data.py | P2 — gap A8 |
| `edit_handlers` → `wagtail.admin.panels`, `ImageChooserPanel`/`StreamFieldPanel`/`SnippetChooserPanel` → `FieldPanel` | 위 모델 4개 | P2 — gap A9 |
| `wagtail.core` → `wagtail`, `modeladmin` → `wagtail_modeladmin`, `USE_L10N` 제거, `wagtailfontawesome` 제거 | settings/base.py · base/wagtail_hooks.py | P4 — gap A11·A12·A5 |
| `Query` import 경로 변경(`wagtail.contrib.search_promotions.models`) | search/views.py · **tests/support/compat.py**(호환 shim) | 새 판에서 옮겨짐 — **검색 기록(F-SEARCH-005)에 영향** |
| `wagtailfontawesome` 번들 CSS·글꼴을 프로젝트 정적 파일로 옮김, 관리 화면 아이콘 CSS는 훅으로 | static/wagtailfontawesome/ · head.html · wagtail_hooks.py | 패키지가 Wagtail 8과 맞지 않음(decisions.md) |
| production: ES 블록 제거, `STORAGES`로 통합, `WAGTAILADMIN_BASE_URL` 이름 변경 | settings/production.py · dev.py | P4 — gap A6 · Django 5.1 · Wagtail 5 |
| `wagtail-modeladmin` 추가 | requirements/base.txt | gap A11 |

### 테스트 실행 현황
| 시점 | 실행 | 통과 | 실패 | 미실행 | 명령 |
|---|---|---|---|---|---|
| 단계 끝 | 점검 3종 | 3 | 0 | 0 | `check.py ids` · `standards` · `expected` |
| 단계 끝 | `manage.py check` | 오류 0 | — | — | `.venv312/bin/python manage.py check` (dev · production 설정 모두) |
| 앱 테스트 | **미실행**(136개) | — | — | 136 | 마이그레이션(단계 3) 전에는 테스트 DB를 만들 수 없다 — 아직 돌리지 않았다 |

### Git diff
`git diff --stat step-2-start`: 19개 파일, +76/−105. 앱 코드 · 설정 · 템플릿 1개 · requirements 1개 · static 신규 · 기록. **tests/ 변경은 `tests/support/compat.py` 한 파일**(호환 shim — 테스트 본문 · tests/expected/ 변경 없음, `check.py expected` 통과).

### 기능 보존
이 단계에서는 앱을 아직 돌리지 못해 **기능 보존을 테스트로 확인하지 못했다**(미실행 136). 단계 3 끝의 전체 회귀가 첫 확인이다.

### 잔여 위험 · 결정
- `StreamField` 8곳은 선언을 그대로 두었다(새 판은 JSON 저장이 기본) — **DB 열 변환은 단계 3 마이그레이션의 일**.
- Django 6.1이 `EMAIL_BACKEND` 설정을 deprecated로 경고한다(`RemovedInDjango2028Warning`) — 지금은 남겨 둔다(추측: 2028까지 동작).
- 관리 화면(범위 밖)은 `manage.py check`만 통과했고 직접 열어 보지 않았다(추측).
- decisions.md 항목 2개(wagtailfontawesome · modeladmin).

### 완료 조건
| 조건 | 충족 | 근거 |
|---|---|---|
| `manage.py check` 오류 0 | 예 | `System check identified no issues (0 silenced).` (dev · production) |
| 앱 코드에 `wagtail.core`/`edit_handlers`/`ImageChooserPanel`/`StreamFieldPanel` 0건(마이그레이션 제외) | 예 | `grep -rnE … bakerydemo --include='*.py'` 결과 없음 |
다음 단계 진입 가능: **예**

## 단계 3 — 마이그레이션과 데이터 (2026-12-10)

### 작업 전 분석
- 변경 예정: `bakerydemo/*/migrations/*.py`(옛 import 8개) · 새 마이그레이션(Wagtail 8이 요구하는 것) · fixture · 복사본 DB(`../bakerydemodb.work`).
- `check.py select --explain`: 마이그레이션 · fixture는 「확정 불가 → 전체 회귀」 패턴 → 단계 끝에 전체 회귀.

### 작업 내용
| 작업 | 바꾼 파일 | 변경 사유 |
|---|---|---|
| 마이그레이션 8개의 `wagtail.core.blocks/fields` → `wagtail.blocks/fields` | `bakerydemo/{base,blog,breads,locations}/migrations/000x_*.py` | P3 — gap A7 (내용 불변, import만) |
| 새 마이그레이션 2개 생성 | `base/migrations/0007_alter_formfield_choices_and_more.py`(폼 필드 4건) · `blog/migrations/0004_alter_blogpagetag_tag.py`(**원본에서도 있던 미반영 변경**) | Wagtail 8 · taggit 새 판이 요구 |
| fixture 변환(라벨 6 · 권한 6 · locale 31) | `base/fixtures/bakerydemo.json` | 새 스키마에서 적재 가능하게(decisions.md) |
| **복사본 DB로 올리기 시험** | `../bakerydemodb.work`(저장소 밖) | P3 — 실제 DB는 건드리지 않았다 |

### 테스트 실행 현황
| 시점 | 실행 | 통과 | 실패 | 미실행 | 명령 |
|---|---|---|---|---|---|
| 첫 전체 회귀(fixture 변환 전) | 136 | 0 | 0 | 136 | 테스트 DB는 생성됨(마이그레이션 적용 성공), fixture 적재 오류 3종(라벨 · 권한 · locale) |
| 단계 끝(전체 회귀) | 136 | **132** | **4** | 0 | `.venv312/bin/python harness/check.py --python .venv312/bin/python all` |
실패 4건: T-API-002-FUNC-003 · T-SEARCH-001-FUNC-004 · T-SEARCH-001-REG-001 · T-SEARCH-001-REG-003 — 모두 **검색 결과**(단계 4에서 원인을 추적한다). 이 단계의 직접 대상 `T-DATA-001/002/003-FUNC-001`은 통과.

### 복사본 DB 올리기 검증(전후 비교 — 같은 스냅샷 스크립트로 양쪽 추출)
| 항목 | 전 | 후 | 결과 |
|---|---|---|---|
| 페이지(id · 제목 · slug · 경로 · live · url_path · 종류) | 31 | 31 | 같음 |
| 이미지 | 37 | 37 | 같음 |
| StreamField 본문 해시(7개 테이블 27행, 블록 id 제외) | — | — | **같음** |
| 태그 13 · 블로그 태그 · 영업시간 42 · 빵 11 · 문의 1 · 유저 1 · 사이트 1 | — | — | 같음 |
| 검색어 기록(Query 3 · 조회수 3) | 3 · 3 | 0 · 0 → **다시 넣어** 3 · 3 | **마이그레이션이 지운다** — 되살림(decisions.md) |
| 권한 충돌 | — | `RuntimeError: 4 permission rename conflict(s)` | 옛 행 4개 삭제 후 `migrate` 성공(decisions.md) |
`update_index`: 72개 색인. 복사본 `manage.py check` 오류 0.

### Git diff
마이그레이션 8개 수정 + 신규 2개 + fixture 1개 + 기록. **tests/ · tests/expected/ 변경 없음**(`check.py expected` 통과).

### 기능 보존(전체 회귀 기준)
132/136 통과. 보존 확인: NAV · HOME · BLOG · BREAD · LOC · CONTACT · GALLERY · PAGE · SITE · DATA 전부, API는 5/6 기능(F-API-002만 1건 실패), SEARCH는 일부 실패(단계 4).

### 잔여 위험 · 결정
- 검색 결과 4건 실패(원인 미확인).
- **실제 DB를 올릴 때** 반드시 두 가지 수동 단계가 필요하다: 권한 충돌 정리 · 검색어 되살리기(단계 5에서 같은 순서로 한다).
- 내 실수: 조사 중 문의 1건을 지웠다가 되살렸다(decisions.md).
- 로컬 이미지 렌디션 · 관리 화면은 확인하지 않았다.

### 완료 조건
| 조건 | 충족 | 근거 |
|---|---|---|
| T-DATA-001/002/003 통과 | 예 | 전체 회귀에서 통과 |
| 복사본 DB: 페이지 31 · 이미지 37 · 종류별 수 불변 · 본문 해시 차이 0 | 예 | 위 전후 비교 |
다음 단계 진입 가능: **예**(단계 4에서 4개 실패를 푼다)

## 단계 4 — 기능 회귀 해소 (2026-12-10) — **미완료(4건 실패 · 사람 결정 반영 대기)**

### 작업 전 분석
- 실패 4건을 기능 ID로 묶으면 F-SEARCH-001(3건) · F-API-002(1건) — 같은 원인 하나다.

### 작업 내용
| 작업 | 바꾼 파일 | 변경 사유 |
|---|---|---|
| 원인 추적(코드 변경 없음) | — | 원본 판을 `git archive legacy-start`로 임시 폴더에 풀어 같은 질의를 비교. 원본은 `BreadPage…search('bread')`가 Bagel을 반환. 원본 색인에 `content_type=wagtailimages.image, object_id=39, title="Rye Bread"` 행이 있고 Bagel 페이지 id도 39 → **ID 충돌로 잘못 포함**. 새 판은 콘텐츠 종류를 구분해 Bagel을 제외 |

### 테스트 실행 현황
| 시점 | 실행 | 통과 | 실패 | 미실행 | 명령 |
|---|---|---|---|---|---|
| 단계 끝(전체 회귀) | 136 | 132 | 4 | 0 | `check.py --python .venv312/bin/python all` |
실패: T-API-002-FUNC-003(총 6→5건) · T-SEARCH-001-FUNC-004 · T-SEARCH-001-REG-001 · T-SEARCH-001-REG-003 (Bagel 한 줄만 다름, 나머지 동일 — REG 비교로 확인).

### Git diff
앱 코드 변경 없음. tests/ · tests/expected/ 변경 없음(`check.py expected` 통과).

### 기능 보존
132/136. 유저가 보는 차이는 **검색 결과에서 Bagel이 빠진 것 하나**(원본의 오검색을 새 판이 바로잡음).

### 잔여 위험 · 결정
- **사람 결정 = 새 판 동작 수용**. 하지만 기대값 4건 반영은 권한 규칙(deny)이 막고, 규칙을 건드리지 말라는 지시에 따라 **하지 않았다**. 그래서 이 단계의 완료 조건(136/136)은 **충족하지 못했다**.
- 사람이 할 일: 규칙을 풀어 4건의 기대값(`tests/test_search.py`의 FUNC-004 · `tests/test_api.py`의 FUNC-003 숫자 6→5, `tests/expected/recorded.json`의 REG-001 · REG-003에서 Bagel 제거)을 고치고 `check.py expected --write` 후 새 태그.

### 완료 조건
| 조건 | 충족 | 근거 |
|---|---|---|
| 통과 136 · 실패 0 · 미실행 0 | **아니오** | 통과 132 · 실패 4 |
| `check.py expected` 통과(기대값 불변) | 예 | 통과 |
다음 단계 진입 가능: **아니오(원칙상)** — 사용자 지시(「마저 진행」)에 따라 예외로 단계 5를 진행하되, 이 예외를 단계 5 리뷰에 남긴다.

## 단계 5 — 최종 통합 (2026-12-10) — **예외 진입(단계 4 미완료)**

> 단계 4 완료 조건(136/136)을 채우지 못했지만, 사용자가 「규칙은 건드리지 말고 마저 진행」이라고 지시해 예외로 진입했다. 남은 실패 4건은 사람 결정(새 판 동작 수용)을 반영할 권한이 막혀 있어서다.

### 작업 전 분석
- 실제 DB 올리기 · 화면 비교 · 최종 검증. 앱 코드 변경 없음 → 영향 범위 분석은 「전체 회귀」.

### 작업 내용
| 작업 | 대상 | 결과 |
|---|---|---|
| 실제 DB 올리기(백업 `../bakerydemodb.before` 확인 → 권한 충돌 4행 정리 → `migrate` → 검색어 3+3 되살림 → `update_index` 72개) | `bakerydemodb`(git 무시) | 전후 스냅샷 10개 항목 동일 · `manage.py check` 0 · `makemigrations --check` 변경 없음 |
| **원본 서버(8041, legacy-start + .venv) vs 새 서버(8040, .venv312)** 27개 주소 비교 | 화면 본문 글 · 링크 · API JSON · 사이트맵 · 상태 코드 · 정적 파일 | **27/27 동일** |
| 일부러 깨 보기(새 판에서) | 25개 변형 | 25/25 잡음 |
| P5 · P7 | — | 이번에 바꾸지 않음(decisions.md) |

### 테스트 실행 현황
| 시점 | 실행 | 통과 | 실패 | 미실행 | 명령 |
|---|---|---|---|---|---|
| 최종 전체 회귀 | 136 | 132 | 4 | 0 | `check.py --python .venv312/bin/python all` |

### Git diff
`git diff --stat legacy-start`: 앱 코드 · 설정 · 마이그레이션 · fixture · requirements · static · 하네스/테스트/기록. `tests/expected/` 변경 없음(`check.py expected` 통과). `.venv` 패키지 39줄 불변 · 태그 `legacy-start`(8ffc78e) 불변.

### 기능 보존
41개 기능 중 39개 자동 테스트 기능: **검색(F-SEARCH-001)과 API 검색 필터(F-API-002)의 1건씩만 「Bagel 제외」로 달라졌다**(사람이 수용하기로 한 새 판 동작). 나머지 기능은 전부 통과. 수동 2개(F-NAV-002 ☰ 동작 · F-SITE-003 파비콘)는 **브라우저로 확인하지 못했다**(서버 쪽 마크업과 302만 확인).

### 잔여 위험
- 기대값 4건 미반영(사람 몫). 반영하면 136/136이 될 것으로 보이지만 **아직 돌려 보지 않았다**(추측).
- ☰ 동작 · 지도 · 관리 화면은 직접 열어 보지 않았다.
- 지원 끝난 JS · 하드코딩 키 · `DEBUG` · debug_toolbar는 그대로(decisions.md).
- Django 6.1이 `EMAIL_BACKEND` · `savepoint()`를 deprecated로 경고(2028 제거 예정).
- production 전용 `uwsgi` · `psycopg2` 설치는 시험하지 못했다.

### 완료 조건
| 조건 | 충족 | 근거 |
|---|---|---|
| Wagtail 8.1 · Django 6 · Python 3.12 | 예 | 8.1.1 · 6.1.4 · 3.12.16, `pip check` 통과 |
| 테스트 전부 통과 · 미실행 0 · 수 불변 | **아니오** | 132/136 · 미실행 0 · 136개 유지 |
| 화면 · API · 데이터 그대로 | 예(검색 Bagel 1건 제외) | 27/27 비교 · 스냅샷 동일 |
| 페이지 31 · 이미지 37 | 예 | 전후 동일 |
| 기준점 · 결과 커밋, 남은 변경 없음 | 예 | `git log` |
최종: **부분 완료 — 4건은 사람 결정 반영 대기**
