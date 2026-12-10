"""Factory — 업무 도메인별 데이터 생성. 테스트는 데이터를 여기서만 만든다.

규칙: 기본값은 인자 기본값, 재정의는 키워드 인자, 의존 데이터(부모 index · 이미지 · 태그)는
있으면 재사용하고 없으면 만든다. 예제 데이터를 바탕으로 쓰고 **경계 데이터만** 더한다."""
import datetime
import json

from bakerydemo.base.models import People
from bakerydemo.blog.models import BlogIndexPage, BlogPage, BlogPeopleRelationship
from bakerydemo.breads.models import BreadPage, BreadsIndexPage, BreadType, Country
from bakerydemo.locations.models import LocationOperatingHours, LocationPage, LocationsIndexPage

_UTC = datetime.timezone.utc
_seq = {"n": 0}


def _next_time():
    """게시 시각이 항상 예제 데이터(2019)보다 뒤이고 서로 다르게."""
    _seq["n"] += 1
    return datetime.datetime(2030, 1, 1, tzinfo=_UTC) + datetime.timedelta(minutes=_seq["n"])


def _body(text):
    return json.dumps([{"type": "paragraph", "value": f"<p>{text}</p>"}])


# ── 빵 ─────────────────────────────────────────────

def make_bread(title="Test Bread", origin="Testland", bread_type="Test type", **fields):
    index = BreadsIndexPage.objects.first()
    country = Country.objects.get_or_create(title=origin)[0] if origin else None
    btype = BreadType.objects.get_or_create(title=bread_type)[0] if bread_type else None
    page = BreadPage(title=title, slug=fields.pop("slug", title.lower().replace(" ", "-")),
                     origin=country, bread_type=btype, live=True,
                     first_published_at=fields.pop("first_published_at", _next_time()),
                     body=fields.pop("body", _body(f"About {title}")), **fields)
    return index.add_child(instance=page)


def add_breads(total):
    """살아 있는 빵이 total 개가 되도록 시험용 빵을 더한다(이미 많으면 그대로)."""
    have = BreadPage.objects.live().count()
    for i in range(have, total):
        make_bread(title=f"Test Bread {i + 1:02d}", slug=f"test-bread-{i + 1:02d}")


# ── 블로그 ─────────────────────────────────────────

def make_blog_post(title="Test Post", date=datetime.date(2030, 1, 1), tags=(), word="", author=None, **fields):
    index = BlogIndexPage.objects.first()
    page = BlogPage(title=title, slug=fields.pop("slug", title.lower().replace(" ", "-")), live=True,
                    date_published=date, first_published_at=_next_time(),
                    body=fields.pop("body", _body(f"{word} text")), **fields)
    for t in tags:
        page.tags.add(t)
    page = index.add_child(instance=page)
    person = author or People.objects.first()
    BlogPeopleRelationship.objects.create(page=page, people=person)
    return page


def add_blog_posts_with_word(word, n):
    for i in range(n):
        make_blog_post(title=f"{word} post {i + 1:02d}", slug=f"{word}-post-{i + 1:02d}", word=word,
                       date=datetime.date(2030, 1, 1) + datetime.timedelta(days=i))


# ── 매장 ───────────────────────────────────────────

def make_location(title="Test Location", hours=None, lat_long="64.1, -21.9", **fields):
    """hours: {"MON": ("09:00", "18:00"), "SUN": None}  (None = 쉬는 날)"""
    index = LocationsIndexPage.objects.first()
    page = LocationPage(title=title, slug=fields.pop("slug", title.lower().replace(" ", "-")), live=True,
                        address="1 Test Street", lat_long=lat_long,
                        body=fields.pop("body", _body("A test location")), **fields)
    page = index.add_child(instance=page)
    for day, span in (hours or {}).items():
        opening, closing = (None, None) if span is None else (datetime.time.fromisoformat(span[0]),
                                                                datetime.time.fromisoformat(span[1]))
        LocationOperatingHours.objects.create(location=page, day=day, opening_time=opening,
                                              closing_time=closing, closed=span is None)
    return page


# ── 문의 폼 입력 ────────────────────────────────────

def contact_form_data(**overrides):
    data = {"subject": "Hi", "your_name": "Kim", "your_email": "k@example.com",
            "purpose": "Comment", "body": "hello"}
    data.update(overrides)
    return data


REGISTRY = {"add_breads": add_breads, "add_blog_posts_with_word": add_blog_posts_with_word,
            "make_bread": make_bread, "make_blog_post": make_blog_post, "make_location": make_location}
