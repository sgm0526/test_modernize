# 테스트 구축 기준 — Fixture · Factory · Parameterized (이 프로젝트의 기술 스택용)

스택: Django `TestCase`(unittest) + Django 테스트 클라이언트 + Wagtail 모델. 외부 테스트 라이브러리를 더하지 않는다
(원본 Python 3.10 · Wagtail 2.16 과 목표 Python 3.12 · Wagtail 8.1 **양쪽에서 같은 테스트가 돌아야** 하므로 의존을 늘리지 않는다).
기존 테스트는 0개였으므로 "기존 구조"는 없다 — 아래가 처음 구조다.

## 1. 구성

```
tests/
├── __init__.py
├── support/
│   ├── compat.py      Wagtail 2.16 ↔ 8.1 import 이름 차이를 한 곳에서 흡수
│   ├── fixtures.py    ExampleSiteTestCase(환경 준비·정리) · frozen_clock · 결과 기록
│   ├── factories.py   조건을 준 데이터 생성: make_bread · add_breads · make_blog_post · make_location …
│   ├── cases.py       Case 데이터 구조 · 케이스 실행기(Given–When–Then 한 흐름)
│   └── verify.py      보이는 글 · 링크 · JSON을 꺼내는 검증 헬퍼(HTML 구조에 기대지 않는다)
├── expected/          원본이 실제로 낸 값(기록 후 고치지 않는다) + MANIFEST.json
└── test_<domain>.py   도메인마다 케이스 표 + 얇은 TestCase
```

## 2. Fixture 기준

- 환경 설정 · 초기화 · 정리는 `ExampleSiteTestCase` **한 곳**에서 한다: 임시 `MEDIA_ROOT` → 키트 이미지 복사 → 기본 Site · Page 삭제 → 예제 데이터(`bakerydemo.json`) 적재 → 검색 색인. 정리는 임시 폴더 삭제.
- 테스트 간 독립성: 클래스마다 `setUpTestData`가 만든 데이터는 테스트 하나가 끝나면 트랜잭션 롤백으로 되돌아간다. 케이스는 **다른 케이스가 만든 데이터에 기대지 않는다**. 케이스가 바꾸는 상태는 케이스 안에서만(`given`).
- 재현성: 시각은 `frozen_clock`으로 고정하고, 무작위 값을 쓰지 않는다. 외부 네트워크(지도 · 메일 서버)를 부르지 않는다(메일은 Django locmem 백엔드).
- 결과 기록: `BAKERY_RESULTS`가 있으면 케이스마다 통과 · 실패를 한 줄씩 남긴다(하네스가 「통과 · 실패 · 미실행」을 센다).

## 3. Factory 기준

- 업무 도메인마다 함수 하나(`make_bread` · `make_blog_post` · `make_location` · `make_form_submission_data`)와, 개수를 늘리는 `add_breads(n)`.
- 기본값은 함수 인자의 기본값, 재정의는 키워드 인자. 의존 데이터(부모 index 페이지 · 이미지 · 태그)는 factory가 **있으면 재사용하고 없으면 만든다**(중복 생성 방지).
- 예제 데이터를 바탕으로 쓰고 factory는 **경계 데이터만** 더한다(예: 빵을 12 · 13개로 맞춤, 같은 낱말의 글 11개, 영업시간 경계).

## 4. Parameterized 기준

- 같은 실행 · 검증 흐름은 케이스 표 한 줄 = 테스트 하나다:

```python
Case("T-LOC-003-FUNC-001", ("F-LOC-003",),
     given=Given(clock=("MON", "09:00")),          # 사전 상태
     when=Get("/locations/reykjavik/"),            # 행동
     then=Then(contains=["This location is currently open"]))   # 보이는 결과
```
- 케이스 하나가 `unittest.subTest`로 돌고, 통과 · 실패가 테스트 ID 단위로 남는다.
- 입력과 기대 결과, 테스트 ID, 기능 ID를 **한 구조**에 둔다. 정상 · 경계 · 직전 · 직후 · 비정상 · 누락 · 권한 · 상태는 케이스를 한 줄 더하는 것으로 확장한다 — 새 테스트 함수를 만들지 않는다.
- 기대값 종류: `Then(...)`의 값이 소스에 있으면 **FUNC**(체크리스트에서 확인한 값), `snapshot=True`면 `tests/expected/`에 원본이 기록한 보이는 글 전체와 같아야 하는 **REG**.

## 5. 검증 헬퍼 기준

- 확인은 보이는 글(`visible_text`) · 링크(`links`) · 목록 순서(`titles`) · 상태 코드 · 리다이렉트 · JSON만으로 한다. `<div class=…>` 같은 구조 · 함수 이름 · 쿼리 수는 확인하지 않는다(`check.py standards`가 막는다).

## 6. 하네스가 막는 위반

| 위반 | 검사 |
|---|---|
| ID 형식 · 중복 · 누락 · 끊어진 참조 · 폐기 ID 재사용 | `check.py ids` |
| 테스트에서 직접 데이터 생성(`add_child` · `objects.create` …) | `check.py standards` |
| Given–When–Then 중 빠진 것 · support를 안 씀 · HTML 구조 확인 | `check.py standards` |
| 기대값 변경 | `check.py expected` |
| 매핑 어긋남 | `check.py ids` (→ `check.py mapping --write`) |

리뷰 규칙: 새 테스트가 기존 fixture · factory · 헬퍼로 쓸 수 있는데 같은 일을 다시 구현했으면 **필수 수정**이다.
