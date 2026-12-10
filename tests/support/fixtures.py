"""Fixture — 환경 준비 · 초기화 · 정리를 한 곳에서."""
import datetime
import json
import os
import shutil
import tempfile
from unittest import mock

from django.conf import settings
from django.core.management import call_command
from django.test import TestCase, override_settings

from tests.support.compat import Page, Site

FIXTURES_DIR = os.path.join(settings.PROJECT_DIR, "base", "fixtures")

# 2019-02-04 는 월요일. `datetime.now().strftime('%a').upper()` 가 MON · TUE … 가 되는 한 주.
_WEEK = {"MON": 4, "TUE": 5, "WED": 6, "THU": 7, "FRI": 8, "SAT": 9, "SUN": 10}


class _Frozen(datetime.datetime):
    fixed = None

    @classmethod
    def now(cls, tz=None):
        return cls.fixed


def frozen_clock(day, hhmm):
    """locations 모델이 보는 현재 시각을 고정한다. with 문으로 쓴다: with frozen_clock("MON", "09:00"):"""
    hour, minute = (int(x) for x in hhmm.split(":"))
    _Frozen.fixed = _Frozen(2019, 2, _WEEK[day], hour, minute)
    return mock.patch("bakerydemo.locations.models.datetime", _Frozen)


class ExampleSiteTestCase(TestCase):
    """원본 서버와 같은 예제 데이터가 든 테스트 DB. 클래스마다 한 번 만들고 테스트마다 되돌린다."""

    @classmethod
    def setUpClass(cls):
        cls._media_dir = tempfile.mkdtemp(prefix="bakery-media-")
        shutil.copytree(os.path.join(FIXTURES_DIR, "media"), cls._media_dir, dirs_exist_ok=True)
        cls._media_override = override_settings(MEDIA_ROOT=cls._media_dir)
        cls._media_override.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._media_override.disable()
        shutil.rmtree(cls._media_dir, ignore_errors=True)

    @classmethod
    def setUpTestData(cls):
        # 설치가 만든 기본 Site · Page 는 예제 데이터에 이미 있으므로 지운다(load_initial_data 와 같은 순서).
        Site.objects.filter(hostname="localhost").delete()
        Page.objects.filter(title="Welcome to your new Wagtail site!").delete()
        call_command("loaddata", os.path.join(FIXTURES_DIR, "bakerydemo.json"), verbosity=0)
        call_command("update_index", verbosity=0)


def record_result(case_id, status):
    """BAKERY_RESULTS 가 있으면 케이스 결과를 한 줄 남긴다(하네스가 통과 · 실패 · 미실행을 센다)."""
    path = os.environ.get("BAKERY_RESULTS")
    if path:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps({"id": case_id, "status": status}) + "\n")
