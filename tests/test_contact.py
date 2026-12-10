"""CONTACT — 문의 폼 · 보내기 · 입력 오류 · CSRF."""
from tests.support.cases import Case, Given, Get, Post, Run, Then, run_cases  # noqa: F401
from tests.support.fixtures import ExampleSiteTestCase
from tests.support.factories import contact_form_data  # noqa: F401

GOOD = contact_form_data()
THANKS = ("Thanks!", "We've received your message and will get back to you shortly.")

CASES = [
    Case("T-CONTACT-001-FUNC-001", ("F-CONTACT-001",),
         given=Given(), when=Get("/contact-us/"),
         then=Then(status=200, contains=("Contact Us", "Subject", "Your Name", "Your Email", "Purpose", "Body",
                                         "Comment", "Question", "Feedback"))),
    Case("T-CONTACT-001-REG-001", ("F-CONTACT-001",),
         given=Given(), when=Get("/contact-us/"), then=Then(snapshot=True)),
    Case("T-CONTACT-002-FUNC-001", ("F-CONTACT-002",),
         given=Given(), when=Post("/contact-us/", GOOD),
         then=Then(status=200, contains=THANKS, submissions=1, mails=1)),
    Case("T-CONTACT-002-FUNC-002", ("F-CONTACT-002",),
         given=Given(), when=Post("/contact-us/", contact_form_data(purpose="Question")),
         then=Then(status=200, contains=THANKS, submissions=1, mails=1)),
    Case("T-CONTACT-002-INT-001", ("F-CONTACT-002", "F-DATA-001"),
         given=Given(csrf=True), when=Post("/contact-us/", GOOD),
         then=Then(status=200, contains=THANKS, submissions=1, mails=1)),
    Case("T-CONTACT-002-REG-001", ("F-CONTACT-002",),
         given=Given(), when=Post("/contact-us/", GOOD), then=Then(snapshot=True)),
    Case("T-CONTACT-003-FUNC-001", ("F-CONTACT-003",),
         given=Given(), when=Post("/contact-us/", contact_form_data(subject="")),
         then=Then(status=200, contains=("This field is required.",), absent=THANKS, submissions=0, mails=0)),
    Case("T-CONTACT-003-FUNC-002", ("F-CONTACT-003",),
         given=Given(), when=Post("/contact-us/", contact_form_data(your_name="")),
         then=Then(status=200, absent=THANKS, submissions=0, mails=0)),
    Case("T-CONTACT-003-FUNC-003", ("F-CONTACT-003",),
         given=Given(), when=Post("/contact-us/", contact_form_data(your_email="")),
         then=Then(status=200, absent=THANKS, submissions=0, mails=0)),
    Case("T-CONTACT-003-FUNC-004", ("F-CONTACT-003",),
         given=Given(), when=Post("/contact-us/", contact_form_data(purpose="")),
         then=Then(status=200, absent=THANKS, submissions=0, mails=0)),
    Case("T-CONTACT-003-FUNC-005", ("F-CONTACT-003",),
         given=Given(), when=Post("/contact-us/", contact_form_data(body="")),
         then=Then(status=200, absent=THANKS, submissions=0, mails=0)),
    Case("T-CONTACT-003-FUNC-006", ("F-CONTACT-003",),
         given=Given(), when=Post("/contact-us/", contact_form_data(your_email="bad")),
         then=Then(status=200, absent=THANKS, submissions=0, mails=0)),
    Case("T-CONTACT-003-FUNC-007", ("F-CONTACT-003",),
         given=Given(), when=Post("/contact-us/", contact_form_data(purpose="Other")),
         then=Then(status=200, absent=THANKS, submissions=0, mails=0)),
    Case("T-CONTACT-003-FUNC-008", ("F-CONTACT-003",),
         given=Given(csrf=True), when=Post("/contact-us/", GOOD, use_token=False),
         then=Then(status=403, submissions=0, mails=0)),
    Case("T-CONTACT-003-REG-002", ("F-CONTACT-003",),
         given=Given(), when=Post("/contact-us/", contact_form_data(your_name="")), then=Then(snapshot=True)),
    Case("T-CONTACT-003-REG-001", ("F-CONTACT-003",),
         given=Given(), when=Post("/contact-us/", contact_form_data(your_email="bad", subject="")),
         then=Then(snapshot=True)),
]


class ContactTests(ExampleSiteTestCase):
    def test_cases(self):
        run_cases(self, CASES)
