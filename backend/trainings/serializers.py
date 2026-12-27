from rest_framework import serializers

from .models import (
    Coach,
    LevelTag,
    Location,
    SessionAttachment,
    SessionTariff,
    SessionTariffPrice,
    SessionTariffDetailItem,
    TrainingDirection,
    TrainingDirectionLocation,
    TrainingDirectionPhoto,
    TrainingPlan,
    TrainingPlanBenefit,
    TrainingSession,
)


class LevelTagSerializer(serializers.ModelSerializer):
    name = serializers.CharField(source="tag", read_only=True)

    class Meta:
        model = LevelTag
        fields = ("id", "tag", "name")


class TrainingDirectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = TrainingDirection
        fields = ("id", "title", "description", "icon", "slug", "is_active")


class LocationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Location
        fields = ("id", "title", "address", "latitude", "longitude")


class CoachSerializer(serializers.ModelSerializer):
    directions = TrainingDirectionSerializer(many=True, read_only=True)
    photo = serializers.SerializerMethodField()

    class Meta:
        model = Coach
        fields = (
            "id",
            "full_name",
            "slug",
            "role",
            "bio",
            "achievements",
            "experience_years",
            "photo",
            "instagram",
            "telegram",
            "phone",
            "email",
            "is_featured",
            "directions",
        )

    def get_photo(self, obj: Coach):
        f = getattr(obj, "photo", None)
        if not f:
            return None
        try:
            return f.url
        except Exception:
            return None


class TrainingPlanBenefitSerializer(serializers.ModelSerializer):
    class Meta:
        model = TrainingPlanBenefit
        fields = ("id", "text", "order")


class TrainingPlanSerializer(serializers.ModelSerializer):
    benefits = TrainingPlanBenefitSerializer(many=True, read_only=True)
    video_file = serializers.SerializerMethodField()
    video_cover_image = serializers.SerializerMethodField()
    category_display = serializers.CharField(
        source="get_category_display", read_only=True
    )

    class Meta:
        model = TrainingPlan
        fields = (
            "id",
            "title",
            "category",
            "category_display",
            "icon",
            "description",
            "video_file",
            "video_cover_image",
            "video_vk_embed_url",
            "price",
            "period",
            "buy_link",
            "buy_label",
            "is_featured",
            "order",
            "benefits",
        )

    def get_video_file(self, obj: TrainingPlan):
        video = getattr(obj, "video_file", None)
        if not video:
            return None
        try:
            return video.url
        except Exception:
            return None

    def get_video_cover_image(self, obj: TrainingPlan):
        image = getattr(obj, "video_cover_image", None)
        if not image:
            return None
        try:
            return image.url
        except Exception:
            return None


class SessionTariffPriceSerializer(serializers.ModelSerializer):
    class Meta:
        model = SessionTariffPrice
        fields = ("id", "label", "price", "order")


class SessionTariffSerializer(serializers.ModelSerializer):
    prices = SessionTariffPriceSerializer(many=True, read_only=True)
    video_file = serializers.SerializerMethodField()
    video_cover_image = serializers.SerializerMethodField()
    category_display = serializers.CharField(
        source="get_category_display", read_only=True
    )

    class Meta:
        model = SessionTariff
        fields = (
            "id",
            "title",
            "category",
            "category_display",
            "description",
            "video_file",
            "video_cover_image",
            "video_vk_embed_url",
            "is_featured",
            "order",
            "prices",
        )

    def get_video_file(self, obj: SessionTariff):
        video = getattr(obj, "video_file", None)
        if not video:
            return None
        try:
            return video.url
        except Exception:
            return None

    def get_video_cover_image(self, obj: SessionTariff):
        image = getattr(obj, "video_cover_image", None)
        if not image:
            return None
        try:
            return image.url
        except Exception:
            return None


class SessionAttachmentSerializer(serializers.ModelSerializer):
    file = serializers.SerializerMethodField()

    class Meta:
        model = SessionAttachment
        fields = ("id", "title", "file")

    def get_file(self, obj):
        f = getattr(obj, "file", None)
        if not f:
            return None
        try:
            return f.url
        except Exception:
            return None


class TrainingSessionSerializer(serializers.ModelSerializer):
    coach = CoachSerializer(read_only=True)
    direction = TrainingDirectionSerializer(read_only=True)
    location = LocationSerializer(read_only=True)
    levels = LevelTagSerializer(many=True, read_only=True)
    duration = serializers.SerializerMethodField()
    is_open = serializers.BooleanField(read_only=True)
    attachments = SessionAttachmentSerializer(many=True, read_only=True)

    class Meta:
        model = TrainingSession
        fields = (
            "id",
            "title",
            "date",
            "start_time",
            "end_time",
            "type",
            "direction",
            "coach",
            "location",
            "levels",
            "intensity",
            "spots_total",
            "spots_available",
            "description",
            "registration_link",
            "color",
            "duration",
            "is_open",
            "attachments",
        )

    def get_duration(self, obj: TrainingSession) -> int:
        return obj.duration_minutes()


class TrainingDirectionPublicSerializer(TrainingDirectionSerializer):
    cover_image = serializers.SerializerMethodField()

    class Meta(TrainingDirectionSerializer.Meta):
        fields = TrainingDirectionSerializer.Meta.fields + (
            "order",
            "benefits",
            "first_session_details",
            "cover_image",
        )

    def get_cover_image(self, obj: TrainingDirection):
        first_photo = next(iter(obj.photos.all()), None)
        if not first_photo or not getattr(first_photo, "image", None):
            return None
        try:
            return first_photo.image.url
        except Exception:
            return None


class TrainingDirectionPhotoSerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()

    class Meta:
        model = TrainingDirectionPhoto
        fields = ("id", "image", "caption", "order")

    def get_image(self, obj: TrainingDirectionPhoto):
        image = getattr(obj, "image", None)
        if not image:
            return None
        try:
            return image.url
        except Exception:
            return None


class TrainingDirectionLocationSerializer(serializers.ModelSerializer):
    title = serializers.CharField(source="location.title", read_only=True)
    address = serializers.CharField(source="location.address", read_only=True)
    latitude = serializers.FloatField(source="location.latitude", read_only=True)
    longitude = serializers.FloatField(source="location.longitude", read_only=True)

    class Meta:
        model = TrainingDirectionLocation
        fields = ("id", "order", "title", "address", "latitude", "longitude")


class TariffDetailItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = SessionTariffDetailItem
        fields = ("id", "subtitle", "description", "order")


class DirectionTariffSerializer(SessionTariffSerializer):
    class Meta(SessionTariffSerializer.Meta):
        fields = SessionTariffSerializer.Meta.fields + ("direction_slug",)


class DirectionTariffDetailSerializer(DirectionTariffSerializer):
    detail_items = TariffDetailItemSerializer(many=True, read_only=True)

    class Meta(DirectionTariffSerializer.Meta):
        fields = DirectionTariffSerializer.Meta.fields + ("detail_items",)


class TrainingDirectionDetailSerializer(TrainingDirectionPublicSerializer):
    locations = TrainingDirectionLocationSerializer(
        many=True, read_only=True, source="direction_locations"
    )
    photos = TrainingDirectionPhotoSerializer(many=True, read_only=True)
    session_tariffs = serializers.SerializerMethodField()

    def get_session_tariffs(self, obj):
        return DirectionTariffSerializer(
            [link.tariff for link in obj.direction_tariffs.all()], many=True
        ).data

    class Meta(TrainingDirectionPublicSerializer.Meta):
        fields = TrainingDirectionPublicSerializer.Meta.fields + (
            "locations",
            "photos",
            "session_tariffs",
        )
