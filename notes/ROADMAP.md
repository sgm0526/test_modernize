# ROADMAP — bakerydemo를 Wagtail 8.1 · Django 6 · Python 3.12로 올리는 순서

> 이 문서는 **계획**이다. 쓰는 시점에는 현대화 작업을 하지 않았다(`git tag`: `legacy-start` · `baseline-tests`). 각 단계의 실행 · 검증 · 리뷰 결과는 6절 양식으로 `notes/REVIEW_LOG.md`에 **이어서** 적는다.
> 먼저 읽을 것: `CLAUDE.md`(공통 컨벤션 · 규칙) → `notes/FEATURE_CHECKLIST.md`(기능 명세) → `harness/TEST_STANDARD.md` → `harness/mapping.json`.

## 1. 맥락 — 지금 무엇이 어떻게 이어져 있나

### 1.1 아키텍처(코드를 직접 열어 확인한 것)

```
브라우저 ──▶ bakerydemo/urls.py ──┬─ wagtail 관리(/admin/ · /documents/)          [범위 밖]
(유저)                            ├─ /search/        → search/views.py → blog·breads·locations 모델 .search()
외부 시스템 ──▶ /api/v2/ ─────────┤                    → templates/search/*
                                  ├─ /api/v2/        → api.py (Wagtail API v2: pages · images · documents)
                                  ├─ /sitemap.xml    → wagtail.contrib.sitemaps
                                  └─ ''              → wagtail 페이지 트리 서빙
                                        │
         페이지 모델(Page)  base: HomePage·StandardPage·GalleryPage·FormPage / blog: BlogIndexPage·BlogPage(RoutablePage 태그)
                            breads: BreadsIndexPage·BreadPage / locations: LocationsIndexPage·LocationPage(영업시간)
                            └ StreamField(body) ← base/blocks.py   └ 템플릿 templates/**  └ 태그 base/templatetags/*
         데이터  SQLite bakerydemodb  (예제: base/fixtures/bakerydemo.json, 페이지 31 · 이미지 37)
```

- 설정은 `settings/{base,dev,production}.py` 셋. `manage.py`는 `dev`를 쓴다. 테스트도 `dev`.
- **프런트**: `templates/base.html`이 jQuery 1.12.4와 bootstrap.js 3.3.7을 불러온다. ☰ 메뉴는 `data-toggle="collapse"`로 이 둘에 기댄다(F-NAV-002).
- **판 묶음(근거: gap.md A1·A2)**: Wagtail 8.1.1은 `Python>=3.11` · `Django>=5.2`를 함께 요구한다. 지금 `Django>=4.0,<4.1` · `wagtail>=2.16,<2.17`이고 Python 3.10이다 → **하나만 올릴 수 없다**.

### 1.2 기능 · 코드 · 테스트 현황

- 기능 41개(`F-…`), 테스트 136개(`T-…`: FUNC 103 · REG 31 · INT 2), 일부러 깨 보기 25/25 잡음, 수동 확인 2개(F-NAV-002 ☰ 동작 · F-SITE-003 파비콘).
- 도메인별 테스트 수: API 18 · BLOG 13 · BREAD 21 · CONTACT 16 · DATA 3 · GALLERY 2 · HOME 4 · LOC 19 · NAV 9 · PAGE 4 · SEARCH 22 · SITE 5.
- 조회: `harness/mapping.json`(기능 → 코드 · 테스트), `check.py select --explain`(변경 → 영향 기능 → 테스트).
- 한계(정직하게): 영향 범위 그래프는 python import · 템플릿 extends/include/load · py 안의 템플릿 문자열만 안다. **설정 · URL · 마이그레이션 · 의존성 파일은 「확정 불가 → 전체 회귀」**로 다룬다 — 이번 올리기의 변경 대부분이 여기에 걸리므로 선별 실행이 줄여 주는 것은 단계 2의 일부뿐이다.

## 2. 문제와 근본 원인(근거: gap.md · problems.md)

| ID | 문제 | 근본 원인 | 영향받는 기능 | 제약 |
|---|---|---|---|---|
| P1 | 판 묶음 | 상한 고정된 requirements(base.txt:1-5 · production.txt) + Wagtail 8.1의 `Python>=3.11` · `Django>=5.2` | 전부 | 하나씩 못 올린다 |
| P2 | 옛 import | `wagtail.core.*` · `edit_handlers` · `ImageChooserPanel` · `StreamFieldPanel`(앱 코드 11개 파일) | 전부(앱이 import 불가) | 새 판 설치 전에는 오류가 보이지 않는다 |
| P3 | 마이그레이션 · StreamField | 마이그레이션 8개가 `wagtail.core.*`를 import · StreamField 8곳 JSON 변환 | F-DATA-001·002 · 본문이 있는 모든 화면 | **데이터 손상 위험** |
| P4 | 분리된 기능 | `modeladmin`이 별도 패키지로 · `USE_L10N` 제거 · ES5 백엔드 삭제 | 관리 화면(범위 밖) · 설정 | 관리 화면은 범위 밖이나 앱이 import 가능해야 한다 |
| P5 | 지원 끝난 JS | jQuery 1.12 · bootstrap 3 JS · html5shiv · respond | F-NAV-002 | 브라우저 수동 확인 필요 |
| P6 | 테스트 0개 | (해결됨 — 기준점) | — | — |
| P7 | 보안 설정 | 하드코딩 키 · `DEBUG=True` · debug_toolbar 항상 켜짐 | — | 올리기와 별개 결정 |

## 3. 최상위 목적 · 완료 조건 · 보존

**목적**: 2022년에 멈춘 사이트를 현행 판으로 올려 보안 지원을 되찾되, 유저가 쓰는 기능과 외부 연동 API는 그대로 둔다.

| 구분 | 완료 조건 | 확인 |
|---|---|---|
| 정량 | Wagtail 8.1.x · Django 6.x · Python 3.12.x | `pip show` · `--version` |
| 정량 | 기능 41개 중 수동 2를 뺀 39개의 테스트 136개 전부 통과, 미실행 0, **테스트 수가 줄지 않음** | `check.py all` |
| 정량 | `pip check` 충돌 0 · `manage.py check` 오류 0 · `check.py ids/standards/expected` 통과 | 명령 출력 |
| 정량 | 복사한 DB 올린 뒤 페이지 31 · 이미지 37 · 종류별 수 불변 | T-DATA-001 · 002 + 수치 |
| 정성 | 화면이 원본과 같다(REG 31개 + 브라우저 수동: 홈 · ☰ · 블로그 태그) | 수동 |
| 정성 | 기준점과 올린 결과가 커밋돼 있고 `legacy-start` · `.venv`가 그대로 | `git log` · `git status` |

**반드시 보존**: FEATURE_CHECKLIST의 기능 41개 전부와 5절에 적은 원본의 의심 동작(고치지 않고 고정)  — 새 판이 이를 바꾸면 테스트가 실패하고, **원본을 재현할지 기대값을 고칠지는 사람이 정해 `decisions.md`에 적는다**.

## 4. 변경 범위

| 바꾼다 | 바꾸지 않는다 |
|---|---|
| `requirements/*.txt` · `.venv312`(새로 만듦) | `.venv/` · 태그 `legacy-start` `baseline-tests` |
| `bakerydemo/**/*.py`의 import · 설정 · 마이그레이션 import · StreamField 선언 | `tests/` 본문 · `tests/expected/` (기준점 뒤) |
| 템플릿(태그 로드 이름 등 새 판이 요구할 때만) · 정적 JS(단계 5, 사람이 정할 때만) | 기능의 동작 · 화면 문구 · API 응답 |
| `harness/mapping.json`의 `code` 연결(새 파일이 생길 때만) | 실제 DB `bakerydemodb`(단계 5 이전에는 복사본만) · `fixtures/bakerydemo.json` |

## 5. 워크플로우 — 5단계(앞 단계의 완료 조건이 참이어야 다음으로)

> 모든 단계가 같은 틀을 따른다: **① 작업 전 영향 분석 → ② 작업 → ③ 영향받는 테스트 선별 실행(`check.py select`) → ④ 단계 끝 전체 회귀(`check.py all`) → ⑤ 리뷰 기록 → ⑥ 완료 조건 확인 후 진입**.
> 기준 태그: 단계 N 시작 때 `git tag step-N-start`(내가 정한다). 영향 분석 명령: `.venv312/bin/python harness/check.py --python .venv312/bin/python select --base step-N-start --explain` (실제 실행은 `--explain` 없이).

### 단계 1 — 새 가상환경과 판 묶음(P1)

| 항목 | 내용 |
|---|---|
| 목적 | Python 3.12 가상환경에 Wagtail 8.1.x · Django 6.x와 의존성을 **충돌 없이** 설치한다 |
| 선행 조건 | `baseline-tests` 태그 · `../bakerydemodb.before` 백업 · `.venv` 무변경 |
| 해결 대상 | P1 (gap A1~A5) |
| 변경 범위 | `requirements/base.txt` · `requirements/production.txt`(핀 갱신) · `.venv312` 생성. 앱 코드 **변경 없음** |
| 작업 방법 | ① `../.tools/python/cpython-3.12.16-*/bin/python3.12 -m venv .venv312` ② `pip install --dry-run`으로 `wagtail==8.1.* django>=6,<7` 해결 가능 여부를 먼저 본다 ③ base.txt를 목표 판으로 고치고 설치 ④ `pip check`. `django-debug-toolbar` · `wagtailfontawesome` · `django-dotenv`가 새 판과 맞는지 본다. 맞지 않으면 대체/제거를 **내가 정해** decisions.md에 적는다(`wagtailfontawesome`는 head.html이 직접 로드: gap A5). production 전용 핀(uwsgi · psycopg2 · boto3 …)은 파일만 갱신하고 설치는 하지 않는다(**추측**: 빌드 도구 필요) |
| 예상 결과 | `.venv312`에서 `pip show wagtail django` 가 8.1.x · 6.x. 앱은 아직 import 오류로 돌지 않는다(정상) |
| 완료 조건 | `pip check` 충돌 0 · `.venv312/bin/python --version` 3.12 · `git status`에 `.venv312` 없음(무시됨) · `.venv`의 `pip list`가 lock-2022와 동일 |
| 기능 / 테스트 | 해당 없음(앱을 아직 못 돌림). `check.py ids · standards · expected`만 돌린다 |
| 후퇴 | `.venv312`를 지우고 다시 만든다. 앱 코드가 그대로라 위험 낮음 |

### 단계 2 — 옛 import · 설정 교정(P2 · P4)

| 항목 | 내용 |
|---|---|
| 목적 | 앱 코드와 설정이 새 판에서 **import 되고 `manage.py check`를 통과**하게 한다 |
| 선행 조건 | 단계 1 완료 |
| 해결 대상 | P2 · P4 (gap A8 · A9 · A11 · A12 · A6) |
| 변경 범위 | `bakerydemo/{base,blog,breads,locations,search}/*.py` · `api.py` · `urls.py` · `settings/*.py` · `base/wagtail_hooks.py` · `base/management/commands/load_initial_data.py` · 템플릿의 `{% load %}` 이름이 바뀔 때만. **마이그레이션 파일은 단계 3** |
| 작업 방법 | ① `wagtail.core` → `wagtail`(`wagtail updatemodulepaths` codemod가 있으면 사용, 없으면 grep 목록 gap A8 순서로) ② `edit_handlers` → `wagtail.admin.panels` · `ImageChooserPanel`/`StreamFieldPanel` → `FieldPanel` ③ `StreamField(...)` 선언을 새 꼴로(블록 목록 · JSON 저장) — **단계 3의 마이그레이션과 짝** ④ `modeladmin` → 분리 패키지 사용 여부 결정(관리 화면 범위 밖이라도 앱이 import 되어야 함) ⑤ `USE_L10N` 제거 · `INSTALLED_APPS` 갱신 ⑥ production의 ES5 설정은 삭제 대신 주석 처리하고 decisions.md에 적는다 |
| 예상 결과 | `manage.py check` 통과. 테스트 DB 생성은 마이그레이션(단계 3)에서 막힐 수 있다(정상) |
| 완료 조건 | `.venv312/bin/python manage.py check` 오류 0 · 앱 코드에 `wagtail.core`/`edit_handlers`/`ImageChooserPanel`/`StreamFieldPanel` 0건(P2 확인 grep) |
| 기능 / 코드 / 테스트 | 영향: 전부 → 선별: `check.py select`가 설정 · urls 변경을 만나 **전체 회귀**로 올린다. 이 단계의 직접 확인은 `manage.py check`와 grep |
| 후퇴 | `git restore`(해당 단계 커밋 전) |

### 단계 3 — 마이그레이션과 데이터(P3)

| 항목 | 내용 |
|---|---|
| 목적 | 빈 DB에 마이그레이션이 끝까지 적용되고, **복사한 실제 DB**가 데이터 손실 없이 올라간다 |
| 선행 조건 | 단계 2 완료 · DB 백업 확인(`../bakerydemodb.before`) |
| 해결 대상 | P3 (gap A7 · A10) |
| 변경 범위 | `bakerydemo/*/migrations/*.py`(옛 import 교정 8개 · 필요하면 StreamField 변환 마이그레이션 추가) · 복사본 DB(`../bakerydemodb.work`). **실제 `bakerydemodb`는 이 단계에서도 건드리지 않는다** |
| 작업 방법 | ① 마이그레이션 8개의 `wagtail.core.*` → 새 경로(내용 불변) ② 빈 DB로 `manage.py test` 시작 시 테스트 DB 생성이 성공하는지 ③ `makemigrations --dry-run`으로 새 판이 요구하는 변경(StreamField JSON 변환 · taggit 등)을 본다 ④ 필요한 마이그레이션을 **한 번에 하나씩** 만든다 ⑤ 복사본 DB(`cp ../bakerydemodb.before ../bakerydemodb.work`)에 `DATABASES NAME`을 임시로 가리켜 `migrate` ⑥ 올리기 전후 페이지 수 · 이미지 수 · StreamField 본문 내용을 비교(차이 0). 올리는 동안 지워지는 데이터가 있으면 gap에 적고 빼 두었다 다시 넣는다 |
| 예상 결과 | 테스트 DB가 만들어진다 → 많은 테스트가 처음으로 돈다(일부 실패는 단계 4의 일) |
| 완료 조건 | `T-DATA-001-FUNC-001` · `T-DATA-002-FUNC-001` · `T-DATA-003-FUNC-001` 통과 · 복사본 DB에서 페이지 31 · 이미지 37 · 종류별 수 불변 · 본문 해시 비교 차이 0 |
| 테스트 선별 | 직접 대상 F-DATA-001·002·003(`T-DATA-*` 3개). 마이그레이션 변경은 「확정 불가」 → **단계 끝에 전체 회귀** |
| 후퇴 | `../bakerydemodb.before`로 DB 복원 · 마이그레이션 파일 `git restore`. 막히면 **판을 나눠** 올린다 — Wagtail 문서의 지원 표로 정한 순서(예: Wagtail 5.2 LTS → 6.x → 7.x → 8.1)로 마이그레이션만 단계별로 적용 |

### 단계 4 — 기능 회귀 해소(P2 · P4 마무리)

| 항목 | 내용 |
|---|---|
| 목적 | **테스트 136개를 전부 통과**시킨다. 테스트와 기대값은 고치지 않는다 |
| 선행 조건 | 단계 3 완료(테스트 DB 생성 성공) |
| 해결 대상 | 새 판이 바꾼 동작: 검색 · API 응답 · 템플릿 태그 · 폼 · 사이트맵 · 이미지 렌디션 등 (**추측**: 어느 것이 실제로 실패할지는 이 단계의 첫 전체 회귀가 알려 준다) |
| 변경 범위 | 앱 코드 · 템플릿 · 설정(새 판이 요구하는 만큼만) |
| 작업 방법 | ① 전체 회귀를 한 번 돌려 실패 목록을 만든다 ② **기능 ID별로** 묶어 원인을 추적한다(에러 원문 → 근거 → 최소 수정). 한 번에 한 기능 ID만 고친다 ③ 고칠 때마다 `check.py select`로 그 기능과 직·간접 연결 기능의 테스트만 돌린다 ④ 새 판이 **원본의 버그를 고쳐 결과가 달라진 것**이면 고치지 말고 멈춰서 사람에게 묻는다(원본 재현 vs 기대값 수정) — 결정은 decisions.md ⑤ 지원 중단 경고는 `-Wa`로 켜 보고 지금 고칠지 남길지 정한다 |
| 예상 결과 | 전부 통과. 달라진 동작은 decisions.md에 까닭과 함께 한 줄씩 |
| 완료 조건 | `check.py all` → 통과 136 · 실패 0 · 미실행 0 · `check.py expected` 통과(기대값 불변) |
| 기능 / 테스트 | 실패한 기능 ID에 매핑된 테스트(`mapping.json`) + 이 기능에 코드를 공유하는 기능(`select --explain`의 「영향받는 기능」) |
| 실패 시 | 원인 추적 → 수정 → 같은 선별 테스트로 재검증. 테스트가 틀렸다고 판단되면 **멈추고** 사람에게 묻는다 |

### 단계 5 — 최종 통합(데이터 · 프런트 · 보안 결정 · 종합 검증)

| 항목 | 내용 |
|---|---|
| 목적 | 실제 DB를 올리고, 지원 끝난 JS · 보안 설정의 처리를 정하고, 완료 조건 전부를 종합 검증한다 |
| 선행 조건 | 단계 4 완료 · 서버가 꺼져 있음 · DB 백업 재확인 |
| 해결 대상 | P5 · P7(결정) + 전체 |
| 변경 범위 | 실제 `bakerydemodb`(백업 뒤) · (정하면) `templates/base.html`/정적 JS · `settings/*`(비밀을 환경변수로 · debug) · `requirements`의 최종 핀 |
| 작업 방법 | ① 실제 DB 올리기: 백업 → `migrate` → 검색 색인 재생성(`update_index`) → 올리기 전후 페이지/이미지 수 비교 ② P5: JS를 그대로 둘지 새 판으로 바꿀지 **내가 정한다**(바꾸면 ☰ 수동 확인 필수) ③ P7: 하드코딩 비밀 · debug_toolbar 조건부 등록은 올리기와 **별개로** 정하고 적는다 ④ 서버를 켜 1부의 화면을 직접 본다(수동 6 항목) ⑤ 전후 비교 보고(`notes/report.md`) |
| 예상 결과 | 완료 조건 전부 참 |
| 완료 조건 | CONTRACT 완료 기준 1~7 전부 · REVIEW_LOG 단계 5 리뷰 「다음 단계 진입」 칸에 「최종 완료」 |
| 테스트 | **전체 회귀(필수)**. 수동: F-NAV-002 ☰ · F-SITE-003 파비콘 · 홈 · 블로그 태그 |
| 후퇴 | `../bakerydemodb.before`로 실제 DB 복원 |

## 6. 리뷰 · 기록 양식 — `notes/REVIEW_LOG.md`에 단계마다 이어서 적는다

규칙: ① 한 파일에 **누적**(지우지 않고 아래에 더한다) ② 「완료 조건 충족 = 예」일 때만 다음 단계 진입 ③ 테스트 · 기대값 변경이 있으면 즉시 중단 ④ 확인하지 못한 것은 「추측」.

```markdown
## 단계 N — <이름> (<날짜>)

### 작업 전 분석
- 변경 예정 파일 · 직접/간접 영향 파일: (check.py select --explain 출력)
- 영향받는 기능 ID: …   선별 테스트: …(N개)   전체 회귀 필요: 예/아니오(까닭: …)

### 작업 내용
| 작업 | 바꾼 파일 | 변경 사유(문제 ID · 근거) |
|---|---|---|

### 테스트 실행 현황
| 시점 | 실행 | 통과 | 실패 | 미실행 | 명령 |
|---|---|---|---|---|---|
| 작업 중(선별) | | | | | |
| 단계 끝(전체 회귀) | | | | | |
실패한 테스트 ID와 원인 · 재검증 결과: …

### Git diff
`git diff --stat step-N-start` 요약: …   범위 밖 변경: 없음/있음(…)   tests/ · tests/expected/ 변경: 없음/있음

### 기능 보존
| 기능 ID | 테스트 ID(통과/전체) | 보존 | 비고 |
|---|---|---|---|

### 잔여 위험 · 결정
- … (decisions.md 항목 번호)

### 완료 조건
| 조건 | 충족 | 근거(명령 출력) |
|---|---|---|
다음 단계 진입 가능: 예/아니오
```

## 7. 실행 순서 요약(체크리스트)

- [ ] 0. `check.py ids` · `standards` · `expected` 통과 확인 · `../bakerydemodb.before` 존재
- [ ] 1. 단계 1 → REVIEW_LOG 기록 → `git tag step-2-start`
- [ ] 2. 단계 2 → 기록 → `git tag step-3-start`
- [ ] 3. 단계 3 → 기록 → `git tag step-4-start`
- [ ] 4. 단계 4 → 기록 → `git tag step-5-start`
- [ ] 5. 단계 5 → 최종 리뷰 · `notes/report.md` · 완료 조건 7개 직접 확인
