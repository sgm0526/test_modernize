# bakerydemo 현대화 — Claude 규칙

Wagtail 2.16 · Django 4.0 · Python 3.10(2022-04-11, 태그 `legacy-start`)을 **Wagtail 8.1 · Django 6 · Python 3.12**로 올린다. 유저가 쓰는 기능과 외부 연동 API(`/api/v2/`)는 그대로여야 한다. 관리 화면(`/admin/`)은 범위 밖이다. 답과 보고는 한국어로 쓴다.

## 1. 지도 — 먼저 읽을 곳

| 무엇 | 어디 |
|---|---|
| 요청 · 유지할 기능 | `notes/request.md` · `notes/FEATURE_CHECKLIST.md`(기능 명세의 정본) · `notes/keep.md`(대응표) |
| 문제 · 차이 분석 | `notes/gap.md` · `notes/problems.md` |
| 작업 순서 · 리뷰 기록 | `notes/ROADMAP.md` · `notes/REVIEW_LOG.md`(단계별 리뷰를 **누적**) · `notes/decisions.md`(내가 정한 판단) |
| 검증 기준 · 테스트 표준 | `harness/CONTRACT.md` · `harness/TEST_STANDARD.md` |
| 기능–코드–테스트 매핑 | `harness/mapping.json`(기계가 읽는 정본) · `harness/ids.json`(용어 사전 · 폐기 ID) |
| 하네스 도구 | `harness/check.py` |
| 테스트 · 원본 기대값 | `tests/` · `tests/expected/` |

## 2. 실행 환경(macOS)

가상환경을 활성화하지 않고 Python을 경로로 부른다. 명령은 저장소 맨 위(`bakerydemo/`)에서 한 줄에 하나씩 친다(`;` `&&` 로 잇지 않는다).

| 하는 일 | 명령 |
|---|---|
| 원본 판 Python (`.venv`, 3.10 — **고치지 않는다**) | `.venv/bin/python` |
| 목표 판 Python (`.venv312`, 3.12 — 올리는 동안 만든다) | `.venv312/bin/python` |
| 서버 | `.venv/bin/python manage.py runserver 8040` |
| Django 테스트(전체) | `.venv/bin/python manage.py test tests` |
| 하네스: ID · 매핑 · 표준 검사 | `.venv/bin/python harness/check.py ids` · `… standards` · `… expected` |
| 하네스: 변경분만 선별 실행 | `.venv/bin/python harness/check.py select --base <태그>` |
| 하네스: 전체 회귀 | `.venv/bin/python harness/check.py all` |
| 일부러 깨 보기 | `.venv/bin/python harness/mutate.py` |

- 올린 뒤에는 위 명령의 Python을 `.venv312/bin/python`으로 바꾼다. `harness/check.py`는 `--python <경로>`로 받는다.
- 하네스 도구는 표준 라이브러리만 쓴다. 키트 Python 3.12는 `../.tools/python/cpython-3.12.16-macos-aarch64-none/bin/python3.12`.
- DB는 `bakerydemodb`(저장소 밖 백업: `../bakerydemodb.before`). 화면 확인용 서버로 **검색·문의를 실제 DB에 보내지 않는다**(Query · FormSubmission 행이 생긴다).

## 3. 공통 ID 컨벤션(하네스가 자동 검사)

1. 기능 ID `F-{DOMAIN}-{NNN}` · 테스트 ID `T-{DOMAIN}-{NNN}-{TYPE}-{NNN}` — 대문자 영문 + 3자리 숫자. 예: `F-BLOG-002` · `T-BLOG-002-FUNC-001`. 테스트 ID의 `{DOMAIN}-{NNN}`은 그 테스트가 **주로** 지키는 기능이다.
2. DOMAIN · TYPE은 `harness/ids.json`의 승인된 용어 사전에서만 고른다. DOMAIN: NAV · HOME · BLOG · BREAD · LOC · SEARCH · CONTACT · GALLERY · PAGE · API · SITE · DATA. TYPE: FUNC(기능 동작) · INT(화면·기능 간 연계) · REG(원본 동작을 고정하는 특성 테스트) · PERF.
3. ID는 저장소에서 유일하다. 리팩터링 · 파일 이동 · 함수 이름 변경에도 **유지**하고, 삭제한 ID는 `harness/ids.json`의 `retired`에 옮기며 **재사용하지 않는다**.
4. 테스트는 지키는 기능 ID를 모두 적는다(`covers`). 한 테스트가 여러 기능을, 한 기능이 여러 테스트를 가질 수 있다(다대다 → `harness/mapping.json`).
5. 기능 · 테스트를 더하거나 바꾸거나 지울 때 `harness/mapping.json`을 함께 고친다(`check.py mapping --write`가 테스트 쪽을 다시 만든다). ID 중복 · 형식 위반 · 누락 · 끊어진 참조는 `check.py ids`가 실패로 알린다 — 실패하면 다음으로 가지 않는다.

## 4. 테스트 표준(요약 — 정본은 `harness/TEST_STANDARD.md`)

- **Given–When–Then**: 모든 기능 중심 테스트는 `given`(데이터 · 시각) → `when`(요청) → `then`(유저가 보는 결과)으로 쓴다. 확인은 화면의 글 · 순서 · 링크 · 상태 코드 · API JSON처럼 **밖에서 보이는 것**으로 한다. HTML 구조 · 함수 이름 · 쿼리 모양은 확인하지 않는다.
- **Fixture**(환경 준비)는 `tests/support/fixtures.py` 한 곳. **Factory**(조건 맞춘 데이터)는 `tests/support/factories.py` 한 곳. 테스트 안에서 `Page.add_child` · `Image.objects.create` 같은 데이터 생성을 직접 하지 않는다. 새 테스트는 기존 fixture · factory · 검증 헬퍼를 **먼저** 찾아 쓴다.
- **Parameterized**: 같은 실행 · 검증 흐름은 케이스 표(`Case(id, covers, given, when, then)`)로 한 줄씩 더한다. 정상 · 경계 · 직전 · 직후 · 비정상 · 누락 · 권한 · 상태를 표에서 고른다.
- 기대값: 계산한 "옳은 값"이 아니라 **원본(태그 `legacy-start` + `.venv`)이 실제로 낸 값**이다. 원본의 버그도 지키고 체크리스트에 `[버그의심]`으로 표시한다.
- 시각에 따라 바뀌는 것은 시각을 고정한다(`frozen_clock`). 테스트는 서로의 상태에 기대지 않는다.

## 5. 폴더 규칙

| 폴더 · 파일 | Claude |
|---|---|
| `notes/` | 묻지 않고 쓴다 (`REVIEW_LOG.md`는 이어 쓰기만 한다) |
| `tests/` | 테스트 스킬로 만들 때만 쓴다. **`tests/expected/`는 고치지 않는다** (기준점 뒤 변경은 `check.py expected`가 막는다) |
| `harness/` | `mapping.json` · `ids.json`은 ID 규칙대로 고친다. `check.py`·`mutate.py`는 묻고 고친다 |
| `requirements/` · `.claude/` | 묻고 고친다 |
| `bakerydemo/`(앱 코드) | 올리기 단계가 승인한 범위만 고친다 |
| `.venv/` · 태그 `legacy-start` · `bakerydemodb` | **건드리지 않는다**(`.venv` 안에 설치하지 않는다) |

## 6. 공통 규칙

- 목표 판으로 **한 번에** 올린다. 막힐 때만 판을 나눠 올린다(후퇴 경로 → ROADMAP).
- 테스트가 실패하면 **테스트와 기대값은 두고** 원인부터 찾는다. 통과가 목적이 되어 명세나 기대값을 바꾸지 않는다. 새 판이 원본 동작을 바꾼 것이면 원본 동작을 재현할지 기대값을 고칠지는 **내가 정하고** `notes/decisions.md`에 까닭과 함께 적는다.
- 단계마다 ROADMAP의 순서를 따른다: 작업 전 영향 범위 분석(`check.py select --explain`) → 작업 → 영향받는 테스트 선별 실행 → 리뷰 기록 → 완료 조건이 참일 때만 다음 단계. **영향 범위를 확정할 수 없으면 전체 회귀**, 단계 끝과 최종 통합 전에는 늘 전체 회귀.
- 커밋 · 태그는 내가 하거나 내가 시킬 때만 한다(권한 파일이 묻는다). push · `reset --hard` · `clean`은 하지 않는다.
- 확인하지 못한 것은 「추측」이라고 쓴다.

## 7. 보고 · 리뷰 형식

1. 결론 한 줄 → 2. 표 하나(구분 | 항목 | 결과 | 근거 = 명령 출력 · 파일:줄) → 3. 읽을 곳 → 4. 내가 판단할 것.
단계 리뷰는 `notes/REVIEW_LOG.md`에 아래 항목을 **이어서** 쓴다: 테스트 현황(통과 · 실패 · 미실행) · `git diff --stat` · 변경 사유 · 기능 보존 여부(기능 ID별) · 잔여 위험 · 다음 단계 진입 가능 여부.
