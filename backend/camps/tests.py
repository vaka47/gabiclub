from datetime import timedelta

from django.contrib import admin
from django.test import RequestFactory, TestCase
from django.utils import timezone

from .models import Camp, CampStatus


class PublicCampsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        today = timezone.localdate()
        for slug, end, status in (
            ("today", 0, CampStatus.UPCOMING),
            ("next", 5, CampStatus.UPCOMING),
            ("expired", -1, CampStatus.UPCOMING),
            ("completed", 2, CampStatus.COMPLETED),
            ("draft", 3, CampStatus.DRAFT),
        ):
            Camp.objects.create(
                title=slug, slug=slug, start_date=today + timedelta(days=end - 1),
                end_date=today + timedelta(days=end), status=status, price_from=100,
                is_featured=True,
            )

    def test_only_announced_and_unexpired_camps_are_public(self):
        for suffix in ("", "?is_featured=1", "?upcoming=true", "featured/"):
            with self.subTest(suffix=suffix):
                data = self.client.get("/api/camps/" + suffix).json()
                rows = data["results"] if isinstance(data, dict) else data
                self.assertEqual({row["slug"] for row in rows}, {"next", "today"})
        for query in ("past=true", "status=completed", "status=draft"):
            self.assertEqual(self.client.get("/api/camps/?" + query).json()["count"], 0)

    def test_old_detail_urls_are_hidden_but_admin_keeps_every_record(self):
        for slug in ("expired", "completed", "draft"):
            self.assertEqual(self.client.get(f"/api/camps/{slug}/").status_code, 404)
        self.assertEqual(self.client.get("/api/camps/today/").status_code, 200)
        request = RequestFactory().get("/admin/camps/camp/")
        self.assertEqual(admin.site._registry[Camp].get_queryset(request).count(), 5)
        self.assertEqual(Camp.objects.count(), 5)
