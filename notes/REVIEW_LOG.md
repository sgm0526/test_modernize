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
