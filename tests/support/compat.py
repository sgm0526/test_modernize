"""Wagtail 2.16 ↔ 8.1 의 import 이름 차이를 한 곳에서 흡수한다.
테스트는 이 모듈만 거쳐 Wagtail을 가져온다 — 판을 올려도 테스트 파일은 그대로 두기 위해서다."""
try:  # Wagtail 3.0+
    from wagtail.models import Page, Site, Collection  # noqa: F401
except ImportError:  # Wagtail 2.x
    from wagtail.core.models import Page, Site, Collection  # noqa: F401

try:  # Wagtail 3.0+
    from wagtail.contrib.forms.models import FormSubmission  # noqa: F401
except ImportError:
    from wagtail.contrib.forms.models import FormSubmission  # noqa: F401

try:  # Wagtail 6+ : Query 는 search_promotions 앱으로 옮겨졌다
    from wagtail.contrib.search_promotions.models import Query, QueryDailyHits  # noqa: F401
except ImportError:  # Wagtail 2.x
    from wagtail.search.models import Query, QueryDailyHits  # noqa: F401
