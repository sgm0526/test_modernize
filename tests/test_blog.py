"""BLOG — 목록 순서 · 태그 필터 · 없는 태그 · 글 상세."""
from tests.support.cases import Case, Given, Get, Post, Run, Then, run_cases  # noqa: F401
from tests.support.fixtures import ExampleSiteTestCase

CASES = [
    Case("T-BLOG-001-FUNC-001", ("F-BLOG-001",),
         given=Given(), when=Get("/blog/"),
         then=Then(status=200, ordered=("The Great Icelandic Baking Show", "Desserts with Benefits", "Bread and Circuses",
                                         "The Joy of (Baking) Soda", "The Greatest Thing Since Sliced Bread",
                                         "Tracking Wild Yeast"))),
    Case("T-BLOG-001-FUNC-002", ("F-BLOG-001",),
         given=Given(prepare=(("make_blog_post", "Newest Post"),)), when=Get("/blog/"),
         then=Then(status=200, ordered=("Newest Post", "The Great Icelandic Baking Show"))),
    Case("T-BLOG-001-REG-001", ("F-BLOG-001",),
         given=Given(), when=Get("/blog/"), then=Then(snapshot=True)),
    Case("T-BLOG-002-FUNC-001", ("F-BLOG-002",),
         given=Given(), when=Get("/blog/tags/yeast/"),
         then=Then(status=200, contains=("Tracking Wild Yeast", "Bread and Circuses", "The Joy of (Baking) Soda"),
                   absent=("The Great Icelandic Baking Show", "Desserts with Benefits"))),
    Case("T-BLOG-002-FUNC-002", ("F-BLOG-002",),
         given=Given(), when=Get("/blog/tags/dessert/"),
         then=Then(status=200, contains=("Desserts with Benefits",), absent=("Bread and Circuses", "Tracking Wild Yeast"))),
    Case("T-BLOG-002-FUNC-003", ("F-BLOG-002",),
         given=Given(), when=Get("/blog/tags/grain/"),
         then=Then(status=200, contains=("The Great Icelandic Baking Show", "The Joy of (Baking) Soda"),
                   absent=("Tracking Wild Yeast",))),
    Case("T-BLOG-002-REG-001", ("F-BLOG-002",),
         given=Given(), when=Get("/blog/tags/yeast/"), then=Then(snapshot=True)),
    Case("T-BLOG-003-FUNC-001", ("F-BLOG-003",),
         given=Given(), when=Get("/blog/tags/nope/"), then=Then(status=302, redirect="/blog/")),
    Case("T-BLOG-003-FUNC-002", ("F-BLOG-003",),
         given=Given(), when=Get("/blog/tags/"), then=Then(status=302, redirect="/blog/")),
    Case("T-BLOG-003-INT-001", ("F-BLOG-003", "F-BLOG-001"),
         given=Given(), when=Get("/blog/tags/nope/", follow=True),
         then=Then(status=200, contains=('There are no blog posts tagged with "nope"', "The Great Icelandic Baking Show"))),
    Case("T-BLOG-004-FUNC-001", ("F-BLOG-004",),
         given=Given(), when=Get("/blog/wild-yeast/"),
         then=Then(status=200, contains=("Tracking Wild Yeast", "Roberta Johnson"), hrefs=("/blog/tags/yeast", "/blog/tags/fermentation"))),
    Case("T-BLOG-004-FUNC-002", ("F-BLOG-004",),
         given=Given(), when=Get("/blog/joy-baking-soda/"),
         then=Then(status=200, contains=("Lightnin' Hopkins", "Roberta Johnson"))),
    Case("T-BLOG-004-REG-001", ("F-BLOG-004",),
         given=Given(), when=Get("/blog/wild-yeast/"), then=Then(snapshot=True)),
]


class BlogTests(ExampleSiteTestCase):
    def test_cases(self):
        run_cases(self, CASES)
