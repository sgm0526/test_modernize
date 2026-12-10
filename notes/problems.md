# 풀 문제 — gap.md에서 고른 것(올리기를 막는 줄 + 기능을 깨뜨릴 수 있는 줄)

| ID | 문제 | 근거 | 완료 상태 | 확인 방법 |
|---|---|---|---|---|
| P1 | 판이 서로 묶여 있다 — Wagtail 8.1은 Python≥3.11 · Django≥5.2를 함께 요구 (gap A1·A2·A3·A4·A5) | requirements/base.txt:1-5 · production.txt | `.venv312`에 wagtail 8.1.x · Django 6.x · Python 3.12가 깔리고 `pip check` 충돌 없음 | `.venv312/bin/python -m pip show wagtail django` · `pip check` |
| P2 | 옛 import 경로 — `wagtail.core`·`edit_handlers`·`ImageChooserPanel`·`StreamFieldPanel` (A8·A9) | gap A8·A9 grep 목록 | 앱 코드에 해당 import가 0건 | `grep -rn "wagtail\.core\|edit_handlers\|ImageChooserPanel\|StreamFieldPanel" bakerydemo --include='*.py'` → 비어 있음 |
| P3 | 마이그레이션 8개가 `wagtail.core.*`를 import (A7) · StreamField 열 변환(A10) — 함께 풀어야 한다 | gap A7·A10 | `manage.py migrate`가 복사본 DB에서 성공, `makemigrations --check`가 깨끗 | `manage.py migrate` · `makemigrations --check --dry-run` |
| P4 | `modeladmin` 분리(A11) · `USE_L10N`(A12) · ES5 백엔드(A6) | gap A6·A11·A12 | `manage.py check`가 0건 오류 | `manage.py check` · `-Wa manage.py test` |
| P5 | 지원 끝난 프런트 JS(jQuery 1.12 · bootstrap 3 JS · html5shiv · respond) 위의 ☰ 메뉴 | templates/base.html:42-43 · includes/head.html:46-47 | ☰ 단추가 새 판에서도 메뉴를 열고 접는다(JS 교체 여부는 결정 기록) | 브라우저로 좁은 창에서 ☰ — **수동** |
| P6 | **기능이 깨지지 않았는지 알 길이 없다**(테스트 0개) | tests 없음 | 기능 ID마다 테스트가 있고 원본에서 모두 통과 | `manage.py test` |
| P7 | 보안: 하드코딩 비밀·`DEBUG=True`·debug_toolbar 항상 켜짐 (C2~C5) | base.py:23,26,176 · urls.py:5,24 | 비밀은 환경변수, 운영 설정에서 debug 꺼짐 — **올리기와 별개로 결정 기록** | `grep SECRET_KEY` · settings 읽기 |

## 올리지 않은 줄(이유 한 줄씩)

| gap 줄 | 이유 |
|---|---|
| C1 취약점 건수 | 올리기로 함께 풀리는 결과이지 별도 작업이 아니다. 직접 측정하지 않아 **추측** |
| C6 `changeme` 비밀번호 | 개발용 예제 파일. 이번 범위(웹 앱 판 올리기) 밖 |
| B 중 F-LOC-003·F-GALLERY-001 위험 | "낮음" — 테스트로 지키는 것으로 충분 |
| A13 ALLOWED_HOSTS | P7로 묶음 |

## 얽힘

- P1은 P2·P3·P4의 선행 조건이다(새 판이 깔려야 import 오류를 본다).
- P2와 P3는 함께 풀어야 한다 — 마이그레이션도 같은 `wagtail.core` 경로를 쓴다.
- P6은 모든 문제보다 **먼저** 한다(기대값은 원본 판에서 뽑아야 한다).
