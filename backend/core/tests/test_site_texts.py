from rest_framework.test import APITestCase

from core.models import SiteText


class SiteTextEndpointTests(APITestCase):
    def test_public_copy_preserves_paragraphs_and_reflects_admin_edits(self):
        record = SiteText.objects.create(key="page.intro", label="Страница", text="Первый абзац.\n\nВторой абзац.")
        response = self.client.get("/api/core/texts/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {record.key: record.text})
        record.text = "Новый текст"
        record.save()
        self.assertEqual(self.client.get("/api/core/texts/").json(), {record.key: "Новый текст"})

    def test_public_endpoint_cannot_change_copy(self):
        response = self.client.post("/api/core/texts/", {"key": "page.intro", "text": "Changed"})
        self.assertEqual(response.status_code, 405)
        self.assertFalse(SiteText.objects.exists())
