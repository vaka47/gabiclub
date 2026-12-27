from __future__ import annotations

from datetime import datetime

from django.core.validators import FileExtensionValidator
from django.db import models
from django.utils.text import slugify


class Training(models.Model):
    """Легаси-модель для простых записей о тренировках."""

    title = models.CharField("Название", max_length=100)
    date = models.DateField("Дата")
    time = models.TimeField("Время")
    coach = models.CharField("Тренер", max_length=100)
    location = models.CharField("Локация", max_length=255)
    type = models.CharField("Тип тренировки", max_length=100)

    class Meta:
        verbose_name = "Тренировка (legacy)"
        verbose_name_plural = "Тренировки (legacy)"

    def __str__(self) -> str:
        return f"{self.title} — {self.date} {self.time}"


class TrainingType(models.TextChoices):
    GROUP = "group", "Групповая"
    MINI_GROUP = "mini_group", "Мини-группа"
    OPEN = "open", "Открытая"
    PERSONAL = "personal", "Индивидуальная"


class TrainingPlanCategory(models.TextChoices):
    PERSONAL = "personal", "Индивидуальные outdoor"
    MINI_GROUP = "mini_group", "Мини-группы"
    ATHLETE = "athlete", "Группы для спортсменов"
    KIDS = "kids", "Группы для детей"


class SessionTariffCategory(models.TextChoices):
    PERSONAL = "personal", "Индивидуальные"
    GROUP = "group", "Групповые"
    SUBSCRIPTION = "subscription", "Абонементы"
    SERVICE = "service", "Сервисы и опции"


class TrainingDirection(models.Model):
    title = models.CharField("Название направления", max_length=100)
    slug = models.SlugField(
        "Слаг",
        max_length=140,
        allow_unicode=True,
        unique=True,
        blank=True,
        null=True,
        help_text="Используется в адресе страницы направления",
    )
    description = models.TextField("Описание", blank=True)
    benefits = models.TextField("Польза от тренировок", blank=True)
    first_session_details = models.TextField("Что будет на первом занятии", blank=True)
    icon = models.CharField(
        "Иконка", max_length=120, blank=True, help_text="CSS-класс или emoji"
    )
    is_active = models.BooleanField("Показывать на сайте", default=False)
    order = models.PositiveIntegerField("Порядок", default=0)

    class Meta:
        ordering = ["title"]
        verbose_name = "Направление"
        verbose_name_plural = "Направления"

    def __str__(self) -> str:
        return self.title


class Location(models.Model):
    title = models.CharField("Название локации", max_length=100)
    address = models.CharField("Адрес", max_length=255, blank=True)
    latitude = models.DecimalField(
        "Широта", max_digits=9, decimal_places=6, null=True, blank=True
    )
    longitude = models.DecimalField(
        "Долгота", max_digits=9, decimal_places=6, null=True, blank=True
    )

    class Meta:
        ordering = ["title"]
        verbose_name = "Локация"
        verbose_name_plural = "Локации"

    def __str__(self) -> str:
        return self.title


class LevelTag(models.Model):
    tag = models.CharField(
        "Название уровня",
        max_length=80,
        unique=True,
        help_text="Например: Начальный, Продвинутый, Любой уровень, PRO.",
    )

    class Meta:
        ordering = ["tag"]
        verbose_name = "Уровень подготовки"
        verbose_name_plural = "Уровни подготовки"

    def __str__(self) -> str:
        return self.tag


class Coach(models.Model):
    full_name = models.CharField("ФИО", max_length=120)
    slug = models.SlugField("Слаг", max_length=140, unique=True, blank=True)
    role = models.CharField("Роль", max_length=120, blank=True)
    directions = models.ManyToManyField(
        TrainingDirection, related_name="coaches", verbose_name="Направления"
    )
    bio = models.TextField("Биография", blank=True)
    achievements = models.TextField("Достижения", blank=True)
    experience_years = models.PositiveIntegerField(
        "Опыт (лет)", default=0, help_text="Полные годы опыта"
    )
    photo = models.ImageField(
        "Фотография", upload_to="coaches/photos/", blank=True
    )
    instagram = models.CharField(
        "Instagram", max_length=100, blank=True, help_text="Имя пользователя или ссылка"
    )
    telegram = models.CharField(
        "Telegram", max_length=100, blank=True, help_text="Имя пользователя или ссылка"
    )
    phone = models.CharField("Телефон", max_length=32, blank=True)
    email = models.EmailField("Email", blank=True)
    is_featured = models.BooleanField(
        "Выводить на главной", default=False
    )

    class Meta:
        ordering = ["full_name"]
        verbose_name = "Тренер"
        verbose_name_plural = "Тренеры"

    def __str__(self) -> str:
        return self.full_name

    def save(self, *args, **kwargs) -> None:
        if not self.slug:
            self.slug = slugify(self.full_name)
        super().save(*args, **kwargs)


class TrainingPlan(models.Model):
    title = models.CharField("Название тарифа", max_length=160)
    category = models.CharField(
        "Категория", max_length=32, choices=TrainingPlanCategory.choices, blank=True
    )
    icon = models.CharField(
        "Иконка", max_length=120, blank=True, help_text="CSS-класс или emoji"
    )
    description = models.TextField("Описание", blank=True)
    video_file = models.FileField(
        "Видео файл",
        upload_to="trainings/plans/videos/",
        blank=True,
        validators=[
            FileExtensionValidator(allowed_extensions=["mp4", "webm", "mov", "m4v"])
        ],
        help_text="Необязательно. Поддерживаются MP4, WebM, MOV и M4V.",
    )
    video_cover_image = models.ImageField(
        "Обложка видео",
        upload_to="trainings/plans/video-covers/",
        blank=True,
        help_text="Необязательно. Показывается перед запуском видео поверх кнопки play.",
    )
    video_vk_embed_url = models.URLField(
        "Ссылка на VK Видео",
        blank=True,
        help_text=(
            "Необязательно. Вставьте embed-ссылку VK Видео. "
            "Если заполнены и ссылка, и файл, на сайте будет показано VK-видео."
        ),
    )
    price = models.DecimalField("Стоимость", max_digits=9, decimal_places=2)
    period = models.CharField("Периодичность", max_length=80)
    buy_link = models.URLField("Ссылка на покупку", blank=True)
    buy_label = models.CharField(
        "Текст кнопки", max_length=60, blank=True, default="Приобрести"
    )
    is_featured = models.BooleanField("Выделенный тариф", default=False)
    order = models.PositiveIntegerField("Порядок", default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["category", "order", "price"]
        verbose_name = "Тариф на тренировки"
        verbose_name_plural = "Тарифы на тренировки"

    def __str__(self) -> str:
        return f"{self.title} ({self.get_category_display()})"


class TrainingPlanBenefit(models.Model):
    plan = models.ForeignKey(
        TrainingPlan, related_name="benefits", on_delete=models.CASCADE
    )
    text = models.CharField("Преимущество", max_length=200)
    order = models.PositiveIntegerField("Порядок", default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Преимущество тарифа"
        verbose_name_plural = "Преимущества тарифов"

    def __str__(self) -> str:
        return self.text


class SessionTariff(models.Model):
    direction_slug = models.SlugField(
        "Адрес карточки только для направлений", max_length=180, allow_unicode=True,
        unique=True, blank=True, null=True,
        help_text="Оставьте пустым для общего раздела тарифов.",
    )
    title = models.CharField("Название", max_length=160)
    category = models.CharField(
        "Тип тарифа", max_length=32, choices=SessionTariffCategory.choices, blank=True
    )
    description = models.TextField("Описание", blank=True)
    video_file = models.FileField(
        "Видео файл",
        upload_to="trainings/session-tariffs/videos/",
        blank=True,
        validators=[
            FileExtensionValidator(allowed_extensions=["mp4", "webm", "mov", "m4v"])
        ],
        help_text="Необязательно. Поддерживаются MP4, WebM, MOV и M4V.",
    )
    video_cover_image = models.ImageField(
        "Обложка видео",
        upload_to="trainings/session-tariffs/video-covers/",
        blank=True,
        help_text="Необязательно. Показывается перед запуском видео поверх кнопки play.",
    )
    video_vk_embed_url = models.URLField(
        "Ссылка на VK Видео",
        blank=True,
        help_text=(
            "Необязательно. Вставьте embed-ссылку VK Видео. "
            "Если заполнены и ссылка, и файл, на сайте будет показано VK-видео."
        ),
    )
    is_featured = models.BooleanField("Выделить", default=False)
    order = models.PositiveIntegerField("Порядок", default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["category", "order", "id"]
        verbose_name = "Тариф занятия"
        verbose_name_plural = "Тарифы занятий"

    def __str__(self) -> str:
        return self.title


class SessionTariffPrice(models.Model):
    tariff = models.ForeignKey(
        SessionTariff, related_name="prices", on_delete=models.CASCADE
    )
    label = models.CharField(
        "Описание стоимости",
        max_length=180,
        help_text="Например: занятие с конкретным тренером или количество посещений",
    )
    price = models.DecimalField("Стоимость", max_digits=9, decimal_places=2)
    order = models.PositiveIntegerField("Порядок", default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Стоимость тарифа занятия"
        verbose_name_plural = "Стоимость тарифа занятия"

    def __str__(self) -> str:
        return f"{self.label} — {self.price}"


class TrainingDirectionLocation(models.Model):
    direction = models.ForeignKey(
        TrainingDirection,
        related_name="direction_locations",
        on_delete=models.CASCADE,
    )
    location = models.ForeignKey(
        Location,
        related_name="direction_links",
        on_delete=models.CASCADE,
    )
    order = models.PositiveIntegerField("Порядок", default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Локация направления"
        verbose_name_plural = "Локации направлений"
        constraints = [
            models.UniqueConstraint(
                fields=("direction", "location"),
                name="unique_training_direction_location",
            )
        ]

    def __str__(self) -> str:
        return f"{self.direction} — {self.location}"


class TrainingDirectionPhoto(models.Model):
    direction = models.ForeignKey(
        TrainingDirection,
        related_name="photos",
        on_delete=models.CASCADE,
    )
    image = models.ImageField("Фотография", upload_to="trainings/directions/")
    caption = models.CharField("Подпись", max_length=180, blank=True)
    order = models.PositiveIntegerField("Порядок", default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Фотография направления"
        verbose_name_plural = "Фотографии направлений"

    def __str__(self) -> str:
        return self.caption or self.image.name


class TrainingSession(models.Model):
    title = models.CharField("Название занятия", max_length=160, blank=True)
    date = models.DateField("Дата")
    start_time = models.TimeField("Начало")
    end_time = models.TimeField("Окончание")
    type = models.CharField("Формат", max_length=15, choices=TrainingType.choices)
    direction = models.ForeignKey(
        TrainingDirection, on_delete=models.CASCADE, related_name="sessions"
    )
    coach = models.ForeignKey(
        Coach, on_delete=models.SET_NULL, null=True, related_name="sessions"
    )
    location = models.ForeignKey(
        Location, on_delete=models.CASCADE, related_name="sessions"
    )
    levels = models.ManyToManyField(LevelTag, related_name="sessions", blank=True)
    intensity = models.CharField("Интенсивность", max_length=80, blank=True)
    spots_total = models.PositiveIntegerField("Всего мест", default=0)
    spots_available = models.PositiveIntegerField(
        "Свободных мест", default=0, help_text="0 если запись закрыта"
    )
    description = models.TextField("Описание", blank=True)
    registration_link = models.URLField("Ссылка на запись", blank=True)
    color = models.CharField(
        "Цвет в календаре", max_length=20, blank=True, default="#006CFF"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["date", "start_time"]
        verbose_name = "Сеанс тренировки"
        verbose_name_plural = "Расписание тренировок"

    def __str__(self) -> str:
        coach = self.coach.full_name if self.coach else ""
        return f"{self.date} {self.start_time} {self.direction} {coach}".strip()

    def duration_minutes(self) -> int:
        start_dt = datetime.combine(self.date, self.start_time)
        end_dt = datetime.combine(self.date, self.end_time)
        return int((end_dt - start_dt).total_seconds() // 60)

    @property
    def is_open(self) -> bool:
        return self.spots_available > 0


class SessionAttachment(models.Model):
    session = models.ForeignKey(
        TrainingSession, related_name="attachments", on_delete=models.CASCADE
    )
    title = models.CharField("Заголовок", max_length=120, blank=True)
    file = models.FileField("Файл", upload_to="trainings/attachments/")

    class Meta:
        verbose_name = "Материал тренировки"
        verbose_name_plural = "Материалы тренировки"

    def __str__(self) -> str:
        return self.title or self.file.name


class SessionTariffDetailItem(models.Model):
    tariff = models.ForeignKey(
        SessionTariff, related_name="detail_items", on_delete=models.CASCADE
    )
    subtitle = models.CharField("Подзаголовок", max_length=180)
    description = models.TextField("Пояснение", blank=True)
    order = models.PositiveIntegerField("Порядок", default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Пункт под описанием тарифа занятия"
        verbose_name_plural = "Пункты под описанием тарифов занятий"

    def __str__(self) -> str:
        return self.subtitle


class TrainingDirectionTariff(models.Model):
    direction = models.ForeignKey(
        TrainingDirection,
        related_name="direction_tariffs",
        on_delete=models.CASCADE,
    )
    tariff = models.ForeignKey(
        SessionTariff,
        related_name="direction_links",
        on_delete=models.CASCADE,
    )
    order = models.PositiveIntegerField("Порядок", default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Тариф направления"
        verbose_name_plural = "Тарифы направлений"
        constraints = [
            models.UniqueConstraint(
                fields=("direction", "tariff"),
                name="unique_training_direction_tariff",
            )
        ]

    def __str__(self) -> str:
        return f"{self.direction} — {self.tariff}"
