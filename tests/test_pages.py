"""GALLERY · PAGE · SITE · DATA — 갤러리 · 일반 페이지 · 404 · 사이트맵 · 푸터 · 데이터 정합성."""
from tests.support.cases import Case, Given, Get, Post, Run, Then, run_cases  # noqa: F401
from tests.support.fixtures import ExampleSiteTestCase
from tests.support.factories import contact_form_data  # noqa: F401

CASES = [
    Case("T-GALLERY-001-FUNC-001", ("F-GALLERY-001",),
         given=Given(), when=Get("/gallery/"),
         then=Then(status=200, ordered=("Gallery", "Some of our best-baked images, from around the world.",
                                         "Breads 1", "Breads 2", "Breads 3", "Breads 4", "Breads 5", "Breads 6",
                                         "Yeast", "Bedouins", "Ølandshvedebrød", "Soda Bread", "Sandwich Bread"),
                   absent=("Roberta Johnson",))),
    Case("T-GALLERY-001-REG-001", ("F-GALLERY-001",),
         given=Given(), when=Get("/gallery/"), then=Then(snapshot=True)),
    Case("T-PAGE-001-FUNC-001", ("F-PAGE-001",),
         given=Given(), when=Get("/about/"),
         then=Then(status=200, contains=("About", "Welcome to the Wagtail Demo Site!"))),
    Case("T-PAGE-001-REG-001", ("F-PAGE-001",),
         given=Given(), when=Get("/about/"), then=Then(snapshot=True)),
    Case("T-PAGE-002-FUNC-001", ("F-PAGE-002",),
         given=Given(), when=Get("/nonexistent/"), then=Then(status=404)),
    Case("T-PAGE-002-REG-001", ("F-PAGE-002",),
         given=Given(), when=Get("/nonexistent/"), then=Then(snapshot=True)),
    Case("T-SITE-001-FUNC-001", ("F-SITE-001",),
         given=Given(), when=Get("/sitemap.xml"), then=Then(status=200, xml_urls=30)),
    Case("T-SITE-001-REG-001", ("F-SITE-001",),
         given=Given(), when=Get("/sitemap.xml"), then=Then(snapshot=True)),
    Case("T-SITE-002-FUNC-001", ("F-SITE-002",),
         given=Given(), when=Get("/"),
         then=Then(status=200, contains=("All rights reserved.", "If you read a lot you're well read"),
                   hrefs=("https://github.com/wagtail/wagtail",))),
    Case("T-SITE-004-FUNC-001", ("F-SITE-004",),
         given=Given(), when=Get("/django-admin/"),
         then=Then(status=302, redirect="/django-admin/login/?next=/django-admin/")),
    Case("T-SITE-004-FUNC-002", ("F-SITE-004",),
         given=Given(), when=Get("/admin/login/"), then=Then(status=200)),
    Case("T-DATA-001-FUNC-001", ("F-DATA-001",),
         given=Given(), when=Run("check", {}),
         then=Then(exit_code=0, counts={"pages": 31, "breads": 11, "posts": 6, "locations": 6})),
    Case("T-DATA-002-FUNC-001", ("F-DATA-002",),
         given=Given(), when=Run("check", {}), then=Then(exit_code=0, counts={"images": 37})),
    Case("T-DATA-003-FUNC-001", ("F-DATA-003",),
         given=Given(), when=Run("check", {}), then=Then(exit_code=0)),
]


class PageTests(ExampleSiteTestCase):
    def test_cases(self):
        run_cases(self, CASES)
