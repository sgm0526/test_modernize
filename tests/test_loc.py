"""LOC — 매장 목록 · 상세 · 영업 상태(시각 고정) · 지도 좌표."""
from tests.support.cases import Case, Given, Get, Post, Run, Then, run_cases  # noqa: F401
from tests.support.fixtures import ExampleSiteTestCase

OPEN = "This location is currently open"
CLOSED = "Sorry, this location is currently closed"
REYK = "/locations/reykjavik/"

CASES = [
    Case("T-LOC-001-FUNC-001", ("F-LOC-001",),
         given=Given(), when=Get("/locations/"),
         then=Then(status=200, ordered=("Akranes", "Hof", "Höfn", "Reykjavik", "Selfoss", "Vik"))),
    Case("T-LOC-001-REG-001", ("F-LOC-001",),
         given=Given(), when=Get("/locations/"), then=Then(snapshot=True)),
    Case("T-LOC-002-FUNC-001", ("F-LOC-002",),
         given=Given(clock=("MON", "12:00")), when=Get(REYK),
         then=Then(status=200, ordered=("Opening hours", "MON", "TUES", "WED", "THUR", "FRI", "SAT", "SUN", "Closed"))),
    Case("T-LOC-002-FUNC-002", ("F-LOC-002",),
         given=Given(clock=("MON", "12:00")), when=Get("/locations/wellington/"),
         then=Then(status=200, ordered=("Opening hours", "MON", "TUES", "Closed"))),
    Case("T-LOC-002-REG-001", ("F-LOC-002",),
         given=Given(clock=("MON", "12:00")), when=Get(REYK), then=Then(snapshot=True)),
    Case("T-LOC-002-REG-002", ("F-LOC-002",),
         given=Given(clock=("MON", "12:00")), when=Get("/locations/wellington/"), then=Then(snapshot=True)),
    Case("T-LOC-003-FUNC-001", ("F-LOC-003",),
         given=Given(clock=("MON", "12:00")), when=Get(REYK), then=Then(status=200, contains=(OPEN,))),
    Case("T-LOC-003-FUNC-002", ("F-LOC-003",),
         given=Given(clock=("MON", "09:00")), when=Get(REYK), then=Then(status=200, contains=(OPEN,))),
    Case("T-LOC-003-FUNC-003", ("F-LOC-003",),
         given=Given(clock=("MON", "18:00")), when=Get(REYK), then=Then(status=200, contains=(OPEN,))),
    Case("T-LOC-003-FUNC-004", ("F-LOC-003",),
         given=Given(clock=("MON", "08:59")), when=Get(REYK), then=Then(status=200, contains=(CLOSED,))),
    Case("T-LOC-003-FUNC-005", ("F-LOC-003",),
         given=Given(clock=("MON", "18:01")), when=Get(REYK), then=Then(status=200, contains=(CLOSED,))),
    Case("T-LOC-003-FUNC-006", ("F-LOC-003",),
         given=Given(clock=("SUN", "12:00")), when=Get(REYK), then=Then(status=200, contains=(CLOSED,))),
    Case("T-LOC-003-FUNC-007", ("F-LOC-003",),
         given=Given(clock=("WED", "12:00")), when=Get(REYK), then=Then(status=200, contains=(OPEN,))),
    Case("T-LOC-003-REG-001", ("F-LOC-003",),
         given=Given(clock=("TUE", "10:00")), when=Get(REYK), then=Then(status=200, contains=(CLOSED,))),
    Case("T-LOC-003-REG-002", ("F-LOC-003",),
         given=Given(clock=("THU", "10:00")), when=Get(REYK), then=Then(status=200, contains=(CLOSED,))),
    Case("T-LOC-003-FUNC-008", ("F-LOC-003",),
         given=Given(clock=("MON", "12:00"), prepare=(("make_location", "Open Test", {"MON": ("09:00", "18:00")}),)),
         when=Get("/locations/open-test/"), then=Then(status=200, contains=(OPEN,))),
    Case("T-LOC-003-FUNC-009", ("F-LOC-003",),
         given=Given(clock=("MON", "12:00"), prepare=(("make_location", "Shut Test", {"MON": None}),)),
         when=Get("/locations/shut-test/"), then=Then(status=200, contains=(CLOSED,))),
    Case("T-LOC-004-FUNC-001", ("F-LOC-004",),
         given=Given(clock=("MON", "12:00")), when=Get(REYK),
         then=Then(status=200, raw_contains=("lat: 64.144018,", "lng:  -21.950953"))),
    Case("T-LOC-004-FUNC-002", ("F-LOC-004",),
         given=Given(clock=("MON", "12:00")), when=Get("/locations/new-york/"),
         then=Then(status=200, raw_contains=("lat: 63.9095213,", "lng: -16.7093877"))),
]


class LocationTests(ExampleSiteTestCase):
    def test_cases(self):
        run_cases(self, CASES)
