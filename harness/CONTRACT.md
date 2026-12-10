# 검증 기준 — 올리기가 끝났다는 것을 무엇으로 아나

## 목표(참이 되어야 하는 것 — 판 번호로)
- Python 3.12.x · Django 6.x · Wagtail 8.1.x 가 `.venv312`에 설치되어 있고 `pip check`가 충돌을 알리지 않는다.
- 원본 `.venv`(Python 3.10 · Django 4.0.10 · Wagtail 2.16.3)와 태그 `legacy-start`는 그대로다.

## 유지할 기능
`notes/FEATURE_CHECKLIST.md`의 기능 41개(F-ID). 기능마다 테스트 ID가 `harness/mapping.json`에 있다(수동 확인 2개는 사유와 함께 manual).

## 완료 기준(내가 돌릴 명령 → 기대하는 결과)

| # | 명령 | 기대 |
|---|---|---|
| 1 | `.venv312/bin/python -m pip show wagtail django` · `.venv312/bin/python --version` | Wagtail 8.1.x · Django 6.x · Python 3.12.x |
| 2 | `.venv312/bin/python harness/check.py ids` · `standards` · `expected` | 모두 통과 |
| 3 | `.venv312/bin/python harness/check.py --python .venv312/bin/python all` | 테스트 통과 = 대상 전부 · 실패 0 · 미실행 0, 테스트 수가 기준점보다 줄지 않음 |
| 4 | `manage.py check` · `makemigrations --check --dry-run`(`.venv312`) | 오류 0 · 새 마이그레이션 없음(있으면 decisions.md에 까닭) |
| 5 | 복사한 DB에서 `manage.py migrate` 후 페이지 수 · 이미지 수 | 페이지 31 · 이미지 37, 종류별 수 불변 |
| 6 | 브라우저 수동: 좁은 창에서 ☰ · 홈 · 블로그 태그 | 메뉴가 열리고 접힌다 / 화면이 원본과 같다 |
| 7 | `git log --oneline` · `git status` | 기준점 태그와 올린 커밋이 있고 남은 변경 없음 |

## 변경 범위
- 고쳐도 되는 것: `bakerydemo/`의 앱 코드 · 템플릿 · 설정 · 마이그레이션 import, `requirements/`, `harness/mapping.json`(code 연결), 새 `.venv312`.
- 고치면 안 되는 것: `tests/`(기준점 뒤) · `tests/expected/` · `.venv/` · 태그 `legacy-start` · 실제 DB의 내용(올리기 단계에서 복사본으로 먼저 검증한 뒤에만 올린다).

## 하네스 점검(구멍) — 3부 점검 결과는 `notes/decisions.md` 「하네스 점검」 절
