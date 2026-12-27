"""Rehearse on a copy first. Reads only the selected tables from a SQLite snapshot."""
from collections import Counter
from decimal import Decimal
import hashlib
from pathlib import Path
import shutil
import sqlite3

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import models, transaction
from django.db.models import Q

from camps.models import Camp, CampDay, CampGalleryImage, CampHighlight, CampInclusion
from core.models import ClubProfile, HeroSlide, SiteText
from shop.models import Product, ProductImage, ProductSize
from trainings.models import (
    Coach, Location, TrainingDirection, TrainingDirectionLocation, TrainingDirectionPhoto,
    TrainingDirectionTariff, SessionTariff, SessionTariffPrice, SessionTariffDetailItem,
)

DIRECTIONS = {"ski": "Лыжи", "skiinginsummer": "Тренировки в лыжном тоннеле"}
TARIFFS = {
    "ski": {"групповая-тренировка", "индивидуальная-тренировка",
            "абонемент-на-месяц-в-группу-начинающих"},
    "skiinginsummer": {"индивидуальная-тренировка", "парная-тренировка"},
}
COPY = {
    "home.coaches_intro", "home.cta_title", "home.cta_body",
    "camps.intro", "camps.join_body", "shop.title", "shop.intro", "shop.contact_note",
    "forms.product_intro", "forms.intro",
}


def checksum(path):
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


class Command(BaseCommand):
    help = "Preview selected GABI content. Writes only with --apply. Use a consistent staging snapshot."

    def add_arguments(self, parser):
        parser.add_argument("--source-db", type=Path, required=True)
        parser.add_argument("--source-media", type=Path, required=True)
        parser.add_argument("--camp", action="append", required=True, help="Explicit camp slug, repeatable")
        parser.add_argument("--apply", action="store_true")

    def handle(self, *args, **opts):
        self.apply = opts["apply"]
        db = opts["source_db"].resolve(strict=True)
        self.media = opts["source_media"].resolve(strict=True)
        self.target = Path(settings.MEDIA_ROOT).resolve()
        if (db == Path(settings.DATABASES["default"]["NAME"]).resolve()
                or self.media == self.target or self.media in self.target.parents
                or self.target in self.media.parents):
            raise CommandError("Source must be separate from production")
        self.pending = {}
        self.source = sqlite3.connect(db.as_uri() + "?mode=ro", uri=True)
        self.source.row_factory = sqlite3.Row
        try:
            self.source.execute("BEGIN")
            with transaction.atomic():
                self.home()
                for slug in DIRECTIONS:
                    self.direction(slug)
                for slug in sorted(set(opts["camp"])):
                    self.camp(slug)
                products = self.rows(Product, is_active=True)
                if not products:
                    raise CommandError("No published products")
                for row in products:
                    item, _ = Product.objects.update_or_create(
                        slug=row["slug"], defaults=self.values(Product, row)
                    )
                    for child in (ProductImage, ProductSize):
                        self.children(child, "product", item, row["id"])
                    self.stdout.write(f"Product: {item.slug}")
                self.stdout.write(f"Files to copy: {len(self.pending)}")
                if not self.apply:
                    transaction.set_rollback(True)
                    self.stdout.write("Preview only. Database changes rolled back.")
                else:
                    for dst, (src, digest) in self.pending.items():
                        dst.parent.mkdir(parents=True, exist_ok=True)
                        with src.open("rb") as reader, dst.open("xb") as writer:
                            shutil.copyfileobj(reader, writer)
                        if checksum(dst) != digest:
                            raise CommandError(f"Media verification failed: {dst.name}")
        finally:
            self.source.close()

    def rows(self, model, **filters):
        table = model._meta.db_table
        where = " AND ".join(f'"{key}" = ?' for key in filters) or "1"
        return self.source.execute(
            f'SELECT * FROM "{table}" WHERE {where} ORDER BY id', tuple(filters.values())
        ).fetchall()

    def one(self, model, **filters):
        rows = self.rows(model, **filters)
        if len(rows) != 1:
            raise CommandError(f"Expected one {model.__name__} for {filters}")
        return rows[0]

    def file(self, name):
        if not name:
            return ""
        src = (self.media / name).resolve(strict=True)
        if self.media not in src.parents or not src.is_file() or not src.stat().st_size:
            raise CommandError(f"Invalid source media: {name}")
        ext = src.suffix.lower()
        if ext not in (".jpg", ".jpeg", ".png", ".webp", ".avif", ".gif"):
            raise CommandError(f"Review media type: {name}")
        digest = checksum(src)
        rel = f"selected/{digest}{ext}"
        dst = self.target / rel
        if self.target not in dst.resolve().parents or dst.is_symlink():
            raise CommandError("Unsafe destination")
        if dst.exists():
            if checksum(dst) != digest:
                raise CommandError(f"Conflicting destination file: {rel}")
        else:
            self.pending[dst] = src, digest
        return rel

    def values(self, model, row):
        result = {}
        for field in model._meta.concrete_fields:
            if field.primary_key or field.is_relation or not field.editable:
                continue
            if model is SessionTariff and field.name in (
                "direction_slug", "video_file", "video_cover_image", "video_vk_embed_url"
            ):
                continue
            value = row[field.column]
            if isinstance(field, models.DecimalField) and value is not None:
                value = str(value)
            if isinstance(field, models.FileField):
                value = self.file(value)
            if isinstance(value, str) and any(host in value.lower() for host in
                                              ("test.gabiclub.ru", "test.api.gabiclub.ru")):
                raise CommandError(f"Staging URL in {model.__name__}.{field.name}")
            result[field.name] = field.to_python(value)
        return result

    def children(self, model, field, target, source_id):
        rows = self.rows(model, **{field + "_id": source_id})
        parent = {field: target}
        model.objects.filter(**parent).delete()
        model.objects.bulk_create([model(**parent, **self.values(model, row)) for row in rows])

    def home(self):
        profile = self.one(ClubProfile)
        target = ClubProfile.objects.get()
        slides = self.rows(HeroSlide, profile_id=profile["id"])
        if not profile["hero_description"].strip() or not slides:
            raise CommandError("Missing hero copy or slides")
        target.hero_description = profile["hero_description"]
        target.save(update_fields=["hero_description"])
        self.children(HeroSlide, "profile", target, profile["id"])
        for key in sorted(COPY):
            row = self.one(SiteText, key=key)
            SiteText.objects.update_or_create(key=key, defaults=self.values(SiteText, row))
        self.stdout.write(f"Home: {len(slides)} slides, {len(COPY)} selected texts")

    def direction(self, slug):
        row = self.one(TrainingDirection, slug=slug, is_active=True)
        if row["title"].strip() != DIRECTIONS[slug]:
            raise CommandError(f"Check direction: {slug}")
        qs = TrainingDirection.objects.filter(Q(slug=slug) | Q(title=row["title"]))
        target = qs.get() if qs.exists() else TrainingDirection()
        if target.slug and target.slug != slug:
            raise CommandError(f"Direction slug conflict: {slug}")
        for key, value in self.values(TrainingDirection, row).items():
            setattr(target, key, value)
        target.save()
        self.children(TrainingDirectionPhoto, "direction", target, row["id"])
        TrainingDirectionLocation.objects.filter(direction=target).delete()
        for link in self.rows(TrainingDirectionLocation, direction_id=row["id"]):
            location = self.one(Location, id=link["location_id"])
            values = self.values(Location, location)
            if not values["title"]:
                values["title"] = values["address"] or f'{values["latitude"]}, {values["longitude"]}'
            place, _ = Location.objects.get_or_create(**values)
            TrainingDirectionLocation.objects.create(direction=target, location=place, order=link["order"])
        self.tariffs(target, row["id"])
        self.stdout.write(f"Direction: {slug}")

    def tariffs(self, direction, source_id):
        # Match by name and every labelled price, never by IDs between databases.
        links = self.rows(TrainingDirectionTariff, direction_id=source_id)
        seen = set()
        direction.direction_tariffs.all().delete()
        for link in links:
            row = self.one(SessionTariff, id=link["tariff_id"])
            slug = row["slug"]
            if slug not in TARIFFS[direction.slug] or slug in seen:
                raise CommandError(f"Unexpected tariff for {direction.slug}: {slug}")
            seen.add(slug)
            prices = self.rows(SessionTariffPrice, tariff_id=row["id"])
            if not prices:
                raise CommandError(f"Missing prices: {slug}")
            expected = Counter((p["label"].strip(), Decimal(str(p["price"]))) for p in prices)
            candidates = SessionTariff.objects.filter(
                direction_slug__isnull=True, title=row["title"]
            ).prefetch_related("prices")
            matching = [
                tariff for tariff in candidates
                if Counter((p.label.strip(), p.price) for p in tariff.prices.all()) == expected
            ]
            if len(matching) > 1:
                raise CommandError(f"Ambiguous production tariff: {slug}")
            if matching:
                target = matching[0]
                self.stdout.write(f"Existing price list: {slug}")
            else:
                target, _ = SessionTariff.objects.update_or_create(
                    direction_slug=slug, defaults=self.values(SessionTariff, row)
                )
                self.children(SessionTariffPrice, "tariff", target, row["id"])
                self.children(SessionTariffDetailItem, "tariff", target, row["id"])
                self.stdout.write(f"Direction-only price list: {slug}")
            TrainingDirectionTariff.objects.create(
                direction=direction, tariff=target, order=link["order"]
            )
        if seen != TARIFFS[direction.slug]:
            raise CommandError(f"Check tariff links for {direction.slug}")

    def camp(self, slug):
        row = self.one(Camp, slug=slug)
        if row["status"] not in ("upcoming", "completed"):
            raise CommandError(f"Unpublished camp: {slug}")
        camp, _ = Camp.objects.update_or_create(slug=slug, defaults=self.values(Camp, row))
        for child in (CampDay, CampGalleryImage, CampHighlight, CampInclusion):
            self.children(child, "camp", camp, row["id"])
        coaches = []
        for link in self.rows(Camp.trainers.through, camp_id=row["id"]):
            coach = self.one(Coach, id=link["coach_id"])
            coaches.append(Coach.objects.get(full_name=coach["full_name"]))
        camp.trainers.set(coaches)
        self.stdout.write(f"Camp: {slug}")
