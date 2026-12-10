"""Case — Given–When–Then 한 줄 = 테스트 하나(Parameterized). 같은 실행 · 검증 흐름이 모든 케이스를 돈다."""
import contextlib
import json
import os
from dataclasses import dataclass, field
from urllib.parse import urlsplit

from django.core import mail
from django.core.management import call_command
from django.db import transaction
from django.test import Client

from tests.support import factories, verify
from tests.support.compat import FormSubmission, Query, QueryDailyHits
from tests.support.fixtures import frozen_clock, record_result

EXPECTED_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "expected", "recorded.json")


@dataclass(frozen=True)
class Given:
    clock: tuple = None            # ("MON", "09:00") — 현재 시각 고정
    prepare: tuple = ()            # (("add_breads", 13),) — factory 이름과 인자
    csrf: bool = False             # True 면 CSRF 검사를 켠 클라이언트


@dataclass(frozen=True)
class Get:
    url: str
    query: dict = field(default_factory=dict)
    follow: bool = False           # True 면 이동을 따라가 마지막 화면을 본다


@dataclass(frozen=True)
class Run:
    command: str                   # manage.py 명령 이름 (화면이 아닌 데이터 확인용)
    options: dict = field(default_factory=dict)


@dataclass(frozen=True)
class Post:
    url: str
    data: dict = field(default_factory=dict)
    use_token: bool = True         # False 면 CSRF 토큰 없이 보낸다


@dataclass(frozen=True)
class Then:
    status: int = None
    redirect: str = None           # 이동한 곳의 경로(+쿼리)
    contains: tuple = ()           # 화면에 보이는 글에 있어야 한다
    ordered: tuple = ()            # 이 순서로 나와야 한다
    absent: tuple = ()             # 있으면 안 된다
    hrefs: tuple = ()              # 링크 주소가 이 순서로(부분 수열) 나와야 한다
    href_count: tuple = None       # (접두사, 개수) — 접두사로 시작하고 접두사와 다른 서로 다른 링크 수
    json: dict = field(default_factory=dict)   # {"점.경로": 값}
    json_keys: tuple = None        # ("점.경로", [키…]) — 그 자리 객체의 키 목록
    raw_contains: tuple = ()       # 응답 원문에 있어야 하는 값(스크립트 안의 좌표 같은 화면 밖 데이터)
    xml_urls: int = None           # 사이트맵의 <url> 수
    counts: dict = field(default_factory=dict)  # {"pages": 31} — DB 행 수
    exit_code: int = None          # Run 의 종료 코드
    submissions: int = None        # 저장된 문의 수 변화
    mails: int = None              # 나간 메일 수
    queries: int = None            # 저장된 검색어 수 변화
    search_hits: int = None        # 검색어 조회수 합계의 변화
    snapshot: bool = False         # True 면 원본이 기록한 화면 전체와 같아야 한다(REG)


@dataclass(frozen=True)
class Case:
    id: str
    covers: tuple
    given: Given = Given()
    when: object = None
    then: Then = Then()


def _recorded():
    if os.path.exists(EXPECTED_FILE):
        with open(EXPECTED_FILE, encoding="utf-8") as f:
            return json.load(f)
    return {}


def _observe(response):
    """snapshot 에 쓰는 '보이는 결과'."""
    ctype = response.get("Content-Type", "")
    if "json" in ctype:
        return {"status": response.status_code, "json": json.loads(response.content)}
    if "xml" in ctype:
        return {"status": response.status_code, "xml_urls": response.content.decode().count("<url>")}
    return {"status": response.status_code,
            "redirect": response.get("Location"),
            "text": verify.visible_text(response.content.decode()) if response.status_code < 300 else "",
            "links": verify.links(response.content.decode()) if response.status_code < 300 else []}


def _hits():
    from django.db.models import Sum
    return QueryDailyHits.objects.aggregate(n=Sum("hits"))["n"] or 0


def _check_counts(tc, case):
    from bakerydemo.blog.models import BlogPage
    from bakerydemo.breads.models import BreadPage
    from bakerydemo.locations.models import LocationPage
    from tests.support.compat import Page
    from wagtail.images.models import Image
    table = {"pages": Page.objects.count, "images": Image.objects.count,
             "breads": BreadPage.objects.count, "posts": BlogPage.objects.count,
             "locations": LocationPage.objects.count}
    for name, want in case.then.counts.items():
        tc.assertEqual(table[name](), want, f"{case.id} {name} 수")


def run_case(tc, case, recorded, new_records):
    # Given
    stack = contextlib.ExitStack()
    if case.given.clock:
        stack.enter_context(frozen_clock(*case.given.clock))
    for name, *args in case.given.prepare:
        factories.REGISTRY[name](*args)
    client = Client(enforce_csrf_checks=case.given.csrf, raise_request_exception=False)
    before = (FormSubmission.objects.count(), len(mail.outbox), Query.objects.count(), _hits())
    # When
    if isinstance(case.when, Run):
        code = 0
        with stack:
            try:
                call_command(case.when.command, **case.when.options)
            except SystemExit as e:
                code = e.code
        tc.assertEqual(code, case.then.exit_code, f"{case.id} 종료 코드")
        _check_counts(tc, case)
        return True
    with stack:
        if isinstance(case.when, Post):
            data = dict(case.when.data)
            if case.given.csrf and case.when.use_token:
                client.get(case.when.url)
                data["csrfmiddlewaretoken"] = client.cookies["csrftoken"].value
            response = client.post(case.when.url, data)
        else:
            response = client.get(case.when.url, case.when.query, follow=case.when.follow)
    # Then
    t = case.then
    body = response.content.decode() if response.status_code < 300 else ""
    text = verify.visible_text(body) if body and "json" not in response.get("Content-Type", "") else ""
    if t.status is not None:
        tc.assertEqual(response.status_code, t.status, f"{case.id} 상태 코드")
    if t.redirect is not None:
        loc = urlsplit(response.get("Location", ""))
        tc.assertEqual(loc.path + (f"?{loc.query}" if loc.query else ""), t.redirect, f"{case.id} 이동")
    for s in t.contains:
        tc.assertIn(s, text, f"{case.id} 화면에 없다: {s}")
    for s in t.absent:
        tc.assertNotIn(s, text, f"{case.id} 화면에 있으면 안 된다: {s}")
    if t.ordered:
        ok, missing = verify.in_order(text, t.ordered)
        tc.assertTrue(ok, f"{case.id} 순서가 다르다 — 못 찾은 것: {missing}")
    if t.hrefs:
        ok, missing = verify.subsequence(verify.links(body), t.hrefs)
        tc.assertTrue(ok, f"{case.id} 링크 순서가 다르다 — 못 찾은 것: {missing}")
    if t.href_count:
        prefix, n = t.href_count
        found = {h for h in verify.links(body) if h.startswith(prefix) and h != prefix}
        tc.assertEqual(len(found), n, f"{case.id} {prefix} 링크 수")
    for s_ in t.raw_contains:
        tc.assertIn(s_, response.content.decode(), f"{case.id} 응답에 없다: {s_}")
    if t.xml_urls is not None:
        tc.assertEqual(response.content.decode().count("<url>"), t.xml_urls, f"{case.id} 사이트맵 url 수")
    _check_counts(tc, case)
    if t.json or t.json_keys:
        data = json.loads(response.content)
        for path, want in t.json.items():
            tc.assertEqual(verify.json_path(data, path), want, f"{case.id} JSON {path}")
        if t.json_keys:
            path, keys = t.json_keys
            tc.assertEqual(sorted(verify.json_path(data, path)), sorted(keys), f"{case.id} JSON 키 {path}")
    if t.submissions is not None:
        tc.assertEqual(FormSubmission.objects.count() - before[0], t.submissions, f"{case.id} 저장된 문의")
    if t.mails is not None:
        tc.assertEqual(len(mail.outbox) - before[1], t.mails, f"{case.id} 나간 메일")
    if t.queries is not None:
        tc.assertEqual(Query.objects.count() - before[2], t.queries, f"{case.id} 저장된 검색어")
    if t.search_hits is not None:
        tc.assertEqual(_hits() - before[3], t.search_hits, f"{case.id} 검색 조회수")
    if t.snapshot:
        got = _observe(response)
        if os.environ.get("BAKERY_RECORD") == "1":
            new_records[case.id] = got
        else:
            tc.assertIn(case.id, recorded, f"{case.id} 원본 기록(tests/expected/recorded.json)이 없다")
            tc.assertEqual(got, recorded[case.id], f"{case.id} 원본이 낸 화면과 다르다")
    return True


def _selected(case):
    only = os.environ.get("BAKERY_TEST_IDS")
    return not only or case.id in only.split(",")


def run_cases(tc, cases):
    """케이스 표를 한 흐름으로 돈다. 케이스마다 subTest · 결과 기록(선택되지 않은 케이스는 건너뛴다)."""
    recorded, new_records = _recorded(), {}
    for case in cases:
        if not _selected(case):
            continue
        status = "fail"
        with tc.subTest(case.id):
            # 케이스마다 데이터가 서로 섞이지 않게 savepoint 안에서 돈다.
            sid = transaction.savepoint()
            try:
                run_case(tc, case, recorded, new_records)
                status = "pass"
            finally:
                transaction.savepoint_rollback(sid)
                record_result(case.id, status)
    if new_records:
        path = os.environ.get("BAKERY_RECORD_OUT")
        if path:
            existing = {}
            if os.path.exists(path):
                with open(path, encoding="utf-8") as f:
                    existing = json.load(f)
            existing.update(new_records)
            with open(path, "w", encoding="utf-8") as f:
                json.dump(existing, f, ensure_ascii=False, indent=1, sort_keys=True)
