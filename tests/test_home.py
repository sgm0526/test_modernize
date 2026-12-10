"""HOME — 홈 첫 화면 · 추천 구역 셋."""
from tests.support.cases import Case, Given, Get, Post, Run, Then, run_cases  # noqa: F401
from tests.support.fixtures import ExampleSiteTestCase

CASES = [
    Case("T-HOME-001-FUNC-001", ("F-HOME-001",),
         given=Given(), when=Get("/"),
         then=Then(status=200, contains=("Welcome to the Wagtail Bakery!",
                                          "A sample site designed to demonstrate the capabilities of the Wagtail Content Management System.",
                                          "Learn more about Wagtail"))),
    Case("T-HOME-001-REG-001", ("F-HOME-001", "F-HOME-002"),
         given=Given(), when=Get("/"), then=Then(snapshot=True)),
    Case("T-HOME-002-FUNC-001", ("F-HOME-002",),
         given=Given(), when=Get("/"),
         then=Then(status=200, ordered=("Breads", "Anadama", "Anpan", "Appam", "Arepa"), absent=("Bagel",))),
    Case("T-HOME-002-FUNC-002", ("F-HOME-002",),
         given=Given(prepare=(("add_breads", 13),)), when=Get("/"),
         then=Then(status=200, ordered=("Anadama", "Anpan", "Appam", "Arepa"), absent=("Test Bread 12", "Bagel"))),
]


class HomeTests(ExampleSiteTestCase):
    def test_cases(self):
        run_cases(self, CASES)
