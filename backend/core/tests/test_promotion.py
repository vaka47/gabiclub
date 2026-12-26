import sqlite3
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import connection
from django.test import TransactionTestCase

from camps.models import Camp, CampGalleryImage
from core.management.commands.promote_selected import COPY, DIRECTIONS
from core.models import ClubProfile, HeroSlide, SiteText
from shop.models import Product, ProductSize, ProductImage
from trainings.models import TrainingDirection, Location, TrainingDirectionLocation, SessionTariff


class ContentPromotionTests(TransactionTestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.source = root / "input.db"
        self.media = root / "media"
        self.out = root / "output"
        self.media.mkdir()
        (self.media / "photo.jpg").write_bytes(b"fixture")
        club = ClubProfile.objects.create(mission="staging", hero_description="intro")
        HeroSlide.objects.create(profile=club, image="photo.jpg")
        for key in COPY | {"about.title"}:
            SiteText.objects.create(key=key, label=key, text="staging")
        place = Location.objects.create(title="Ski spot", latitude="60.123456", longitude="31.78")
        for slug, title in DIRECTIONS.items():
            item = TrainingDirection.objects.create(slug=slug, title=title, is_active=True)
            TrainingDirectionLocation.objects.create(direction=item, location=place)
        product = Product.objects.create(name="Vest", price=100)
        ProductImage.objects.create(product=product, image="photo.jpg")
        ProductSize.objects.create(product=product, label="M")
        camp = Camp.objects.create(title="Camp", slug="camp-test", start_date="2027-01-02",
                                   end_date="2027-01-07", price_from=200)
        CampGalleryImage.objects.create(camp=camp, image="photo.jpg")
        db = sqlite3.connect(self.source)
        connection.connection.backup(db)
        db.close()
        ClubProfile.objects.update(mission="live", hero_description="old")
        HeroSlide.objects.all().delete()
        SiteText.objects.all().delete()
        TrainingDirection.objects.all().delete()
        self.ski = TrainingDirection.objects.create(title="Лыжи")
        TrainingDirection.objects.create(title="ОФП")
        SessionTariff.objects.create(title="Old tariff")
        Product.objects.all().delete()
        Camp.objects.all().delete()

    def promote(self, *args):
        with self.settings(MEDIA_ROOT=self.out):
            call_command("promote_selected", "--source-db", str(self.source),
                         "--source-media", str(self.media), "--camp", "camp-test",
                         *args, stdout=StringIO())

    def test_preview_and_repeat(self):
        self.promote()
        self.assertFalse(self.out.exists())
        self.assertEqual(ClubProfile.objects.get().hero_description, "old")
        self.assertFalse(Product.objects.exists())
        self.promote("--apply")
        self.promote("--apply")
        self.assertEqual(ClubProfile.objects.get().hero_description, "intro")
        self.assertEqual(ClubProfile.objects.get().mission, "live")
        self.assertFalse(SiteText.objects.filter(key="about.title").exists())
        self.assertEqual(SessionTariff.objects.get().title, "Old tariff")
        self.assertEqual(TrainingDirection.objects.get(slug="ski").pk, self.ski.pk)
        self.assertEqual(TrainingDirection.objects.count(), 3)
        self.assertEqual(TrainingDirectionLocation.objects.count(), 2)
        self.assertEqual(Location.objects.count(), 1)
        self.assertEqual(ProductSize.objects.get().label, "M")
        self.assertEqual(len(list(self.out.rglob("*.jpg"))), 1)
        self.assertEqual(CampGalleryImage.objects.get().image.name, HeroSlide.objects.get().image.name)
        self.assertEqual(self.client.get("/api/trainings/directions/ski/").status_code, 200)
        self.assertEqual(len(self.client.get("/api/trainings/directions/").json()), 2)

    def test_unknown_camp_rolls_back(self):
        with self.assertRaises(CommandError):
            self.promote("--apply", "--camp", "missing")
        self.assertFalse(self.out.exists())
        self.assertFalse(TrainingDirection.objects.filter(slug="ski").exists())
        self.assertEqual(ClubProfile.objects.get().hero_description, "old")
