"""NAV — 메뉴 · 빵 부스러기 · 헤더 검색 상자. 기대값: 원본(legacy-start) 출력."""
from tests.support.cases import Case, Given, Get, Post, Run, Then, run_cases  # noqa: F401
from tests.support.fixtures import ExampleSiteTestCase

MENU = ("/breads/", "/locations/", "/blog/", "/gallery/", "/contact-us/", "/about/")

CASES = [
    Case("T-NAV-001-FUNC-001", ("F-NAV-001",),
         given=Given(), when=Get("/"),
         then=Then(status=200, ordered=("Breads", "Locations", "Blog", "Gallery", "Contact Us", "About"), hrefs=MENU)),
    Case("T-NAV-001-FUNC-002", ("F-NAV-001",),
         given=Given(), when=Get("/blog/"),
         then=Then(status=200, hrefs=MENU)),
    Case("T-NAV-001-REG-001", ("F-NAV-001", "F-HOME-001"),
         given=Given(), when=Get("/"), then=Then(snapshot=True)),
    Case("T-NAV-002-FUNC-001", ("F-NAV-002",),
         given=Given(), when=Get("/"), then=Then(status=200, contains=("Toggle navigation",))),
    Case("T-NAV-002-FUNC-002", ("F-NAV-002",),
         given=Given(), when=Get("/"),
         then=Then(status=200, raw_contains=('data-target="#main-navigation"', 'id="main-navigation"'))),
    Case("T-NAV-003-FUNC-001", ("F-NAV-003",),
         given=Given(), when=Get("/breads/anpan/"),
         then=Then(status=200, ordered=("Home", "Breads", "Anpan"))),
    Case("T-NAV-003-FUNC-002", ("F-NAV-003",),
         given=Given(), when=Get("/"), then=Then(status=200, absent=("About Home",))),
    Case("T-NAV-003-REG-001", ("F-NAV-003", "F-BREAD-003"),
         given=Given(), when=Get("/breads/anpan/"), then=Then(snapshot=True)),
    Case("T-NAV-004-FUNC-001", ("F-NAV-004", "F-SEARCH-001"),
         given=Given(), when=Get("/search", {"q": "bread"}),
         then=Then(status=301, redirect="/search/?q=bread")),
]


class NavTests(ExampleSiteTestCase):
    def test_cases(self):
        run_cases(self, CASES)
