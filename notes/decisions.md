# 판단 기록 — 내가 정한 것을 까닭과 함께 한 줄씩

형식: `날짜 | 결정 | 까닭 | 근거`

2026-12-10 | 체크리스트 정본을 `FEATURE_CHECKLIST.md`, `keep.md`는 대응표로 둔다 | 교안은 keep.md를 가리키지만 기능 ID · 데이터 설계를 담으려면 한 파일이 더 커야 한다 | 지시문 「기능 중심 체크리스트 설계」
2026-12-10 | 커밋 · 태그 명령을 권한 파일에서 deny가 아니라 ask로 둔다 | 이 실습은 Claude가 끝까지 진행하므로 deny면 진행이 막힌다. ask는 사람이 매번 승인한다. push · reset --hard · clean 은 deny | .claude/settings.json
2026-12-10 | 기대값 변경 deny 규칙은 기준점 태그를 단 뒤에 더한다 | 기대값을 한 번 기록해야 해서 그 전에 deny면 기록이 막힌다. 기록 뒤에는 `check.py expected`(해시 + git 태그 비교)가 Bash로 고치는 길까지 막는다 | harness/check.py
2026-12-10 | F-DATA-003을 「makemigrations --check 변경 없음」에서 「마이그레이션 적용 + manage.py check 통과」로 바꿨다 | 원본에서도 `blog/0004_alter_blogpagetag_tag` 미반영 변경이 있어 원래 기준으로는 원본에서 실패한다 | 원본 실행 결과(2026-12-10)
2026-12-10 | 원본의 버그(검색 공백 500 · 문의 오류 문구 Subject만 · 화 · 목 영업 상태 · slug 불일치 …)는 고치지 않고 기대값으로 고정한다 | 이번 일은 판 올리기이고 기능 개선이 아니다. 새 판이 값을 바꾸면 그때 내가 정한다 | FEATURE_CHECKLIST 5절
2026-12-10 | 검색 · 문의를 실제 DB에 보내 확인하지 않는다 | 조사 중 문의 2건 · 검색 기록 5건이 실제 DB에 생겨 fixture 값(chocolate · london · circus)으로 되돌렸다 | 이후 확인은 테스트 DB로만

## 하네스 점검 (3부 구멍 점검)

| 구멍 후보 | 막히나 | 근거 / 조치 |
|---|---|---|
| Edit · Write 도구로 `tests/expected/` 변경 | 기준점 뒤 deny 규칙 | .claude/settings.json (기준점 커밋 때 추가) |
| Bash(`sed -i` · `python -c` · `>` 리다이렉트)로 기대값 변경 | **권한 규칙만으로는 못 막는다** → 해시 검사로 막는다 | `check.py expected`: MANIFEST.json 해시 + `git diff baseline-tests -- tests/expected`. `check.py all`에 포함 |
| 기대값이 아니라 **테스트 본문**을 고쳐 통과시킴 | 기준점 뒤 `tests/test_*.py` 변경 deny. support/ 는 ask | `check.py select`가 tests/support 변경을 「전체 회귀」로 올린다 |
| 원본 `.venv`에 설치 | `.venv/bin/python -m pip install` · `.venv/bin/pip` deny. 다른 Python의 `--target .venv`, `cp` 같은 길은 규칙으로 못 막는다 | 완료 확인 6: `.venv/bin/python -m pip list`가 lock-2022와 같은가(`../setup/kituv.py pip list -p .venv`) |
| 실제 DB(`bakerydemodb`) 변경 | `manage.py migrate` ask · `rm … bakerydemodb` deny · 올리기 전에 `../bakerydemodb.before` 복사 | 규칙 + 복사본 |
| 「됐다」를 무엇으로 아나 | 말이 아니라 `check.py all`의 `[테스트 현황] 통과 N · 실패 0 · 미실행 0` 출력 | CONTRACT 완료 기준 3 |
| 커밋에 셋업 파일이 끼나 | `.gitignore`가 `.venv*/` · `harness/results/` · `bakerydemodb` 제외 | `git status`로 확인 |
| 테스트 수가 몰래 줄어듦 | `check.py ids`가 mapping.json ↔ 테스트 소스 불일치를 실패로 알린다 | 134→136개 변동도 mapping 갱신 없이는 실패 |
| 케이스를 `Then()`처럼 아무것도 확인하지 않게 만듦 | **못 막는다**(구멍) — 일부러 깨 보기(`mutate.py`)가 25개 변형으로 잡는지 본다 | 리뷰 항목으로 둔다 |
2026-12-10 | requirements의 `elasticsearch==5.5.3` · `aws-requests-auth` · `botocore` 핀을 뺐다 | Wagtail 8에는 elasticsearch5 검색 백엔드가 없고(gap A6, **추측**: 삭제 시점은 문서로 확인 안 함) 그 설정만 이 패키지들을 쓴다. production.py의 ES 블록 처리는 단계 2 | 단계 1
2026-12-10 | 목표 Django는 `>=6.0,<6.2`(설치 해결: 6.1.4), Wagtail `>=8.1,<8.2`(8.1.1) | 지시의 「Django 6」를 6.x 안으로, Wagtail 8.1 한 줄로 고정 | `pip install --dry-run` 결과
2026-12-10 | `wagtailfontawesome` 패키지를 뺐다 — 번들 CSS·글꼴(원본 판의 정적 파일)을 `bakerydemo/static/wagtailfontawesome/`로 옮겨 쓴다 | 패키지가 Wagtail 8과 맞지 않는다(`wagtail.core.hooks` import 실패 · Python 3.12에 없는 `pkg_resources`). 하던 일은 정적 CSS를 내려주는 것뿐이고 같은 파일을 쓰므로 화면은 같다. 관리 화면 아이콘 CSS는 `insert_global_admin_css` 훅으로 직접 넣었다 | 단계 2 · gap A5(추측이던 것을 확인)
2026-12-10 | 관리 화면용 `modeladmin`은 분리 패키지 `wagtail-modeladmin>=2.5`(Wagtail ≥7 지원)로 옮겼다 | 관리 화면은 범위 밖이지만 앱이 import 되어야 하고 메뉴 등록 코드를 유지하는 것이 가장 작은 변경이다 | 단계 2 · gap A11
2026-12-10 | 예제 데이터 `base/fixtures/bakerydemo.json`의 모델 라벨 6곳을 `wagtailsearch.query(dailyhits)` → `wagtailsearchpromotions.query(dailyhits)`로 바꿨다(값은 그대로) | Wagtail 8에서 검색어 모델(Query · QueryDailyHits)이 `wagtail.contrib.search_promotions`(앱 라벨 wagtailsearchpromotions)로 옮겨져, 옛 라벨로는 fixture 적재가 실패한다. 테스트 기대값(`tests/expected/`)은 건드리지 않았다 | 단계 3 · fixture 적재 오류 `Invalid model identifier`
2026-12-10 | 예제 데이터 fixture를 새 스키마에 맞춰 변환했다: `grouppagepermission.permission_type`(add·edit·publish·lock) → `permission`(add_page·change_page·publish_page·lock_page 자연키), 모든 페이지에 `locale: 1` 추가 | Wagtail 8 스키마에서 옛 필드가 없고 `locale`이 필수라 적재가 실패한다. 데이터의 의미(권한 · 페이지 · 값)는 그대로, 테스트 기대값은 건드리지 않았다 | 단계 3 · fixture 적재 오류 2건
2026-12-10 | 실제 DB 올리기에서 **권한 충돌 4건**(옛 `*_pagerevision` ↔ 새 `*_revision`)이 나면, 어느 그룹 · 유저에도 연결되지 않은 옛 행(id 145~148)을 지우고 `migrate`를 다시 돌린다 | Wagtail의 모델 이름 변경(PageRevision→Revision)과 Django 권한 자동 생성이 충돌한다(`RuntimeError: 4 permission rename conflict(s)`). 지우기 전에 `auth_group_permissions` · `auth_user_user_permissions` 참조 0건을 확인했다 | 단계 3 · 복사본 DB에서 해결해 봄
2026-12-10 | 올리기 뒤 **검색어 기록 3건 + 조회수 3건을 새 테이블에 다시 넣는다**(`wagtailsearchpromotions_query` · `_querydailyhits`) | Wagtail 마이그레이션이 옛 테이블 `wagtailsearch_query*`를 지우고 새 테이블을 비워 둔다(복사본에서 확인: 올린 뒤 0건). 올리기 전 값을 저장해 두었다가 되살린다 | 단계 3 · 복사본 DB 검증
2026-12-10 | **정정 — 내 실수**: 조사 중 실제 DB의 검색어 기록을 지울 때 fixture의 원본 문의(`formsubmission` pk 1)까지 지웠다. 실제 DB와 백업(`../bakerydemodb.before`)에 fixture 값 그대로 되살렸다(id 1 · page 69 · 2019-02-15 16:56:48.939). 이후 `pre.json` 스냅샷과 비교했을 때 문의 1건이 같다 | 원본 DB의 문의가 fixture에도 있다는 것을 지울 때 확인하지 않았다 | 단계 3
2026-12-10 | 검색 결과 차이(Bagel 제외): **새 판 동작을 받아들이기로 정했다(사람 결정)**. 그러나 기대값 4건(T-SEARCH-001-FUNC-004 · REG-001 · REG-003, T-API-002-FUNC-003)은 아직 **고치지 않았다** | 원본 2.16 DB 검색이 이미지 id 39("Rye Bread")를 페이지 id 39(Bagel)로 착각한 ID 충돌 버그이고, 새 판이 바로잡았다(레거시 색인 행 `content_type=wagtailimages.image · object_id=39`로 확인). 기대값 파일과 테스트 파일 변경은 권한 규칙(deny)이 막고 규칙을 풀지 말라는 지시를 받았다 | 단계 4 — **남은 일**: 사람이 규칙을 풀어 주거나 직접 4건을 고친 뒤 `check.py expected --write`와 새 기준점 태그
2026-12-10 | P5 지원 끝난 JS(jQuery 1.12.4 · bootstrap 3 JS · html5shiv · respond)는 **이번에 바꾸지 않았다** | 목표는 기능 보존이고 JS 교체는 ☰ 동작을 브라우저로 직접 확인해야 안전하다(나는 브라우저를 열지 못했다). 서버 쪽 마크업 계약(T-NAV-002-FUNC-002)과 파일 서빙(200)만 확인했다 | 단계 5 — **후속 과제로 남김**
2026-12-10 | P7 보안 설정(하드코딩 SECRET_KEY · Google Maps API 키 · `DEBUG=True` · debug_toolbar 항상 등록)은 **이번에 바꾸지 않았다** | 올리기와 별개 문제이고 동작을 바꿀 수 있어 사람이 정할 일이다. 두 키는 Wagtail 공개 데모 값이다. **정정**: 앞서 GitHub push 보고에서 「실제 시크릿 없음」이라고 했는데, 소문자 패턴만 검사해 `GOOGLE_MAP_API_KEY`(base.py:173)를 놓쳤다. 공개 데모 키로 보이지만 이미 공개 저장소(test_modernize)에 올라가 있다 | 단계 5
