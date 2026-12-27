from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Camp, CampStatus
from .serializers import CampListSerializer, CampSerializer


class CampViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Camp.objects.prefetch_related("highlights", "program", "gallery")
    serializer_class = CampSerializer
    lookup_field = "slug"
    filter_backends = (DjangoFilterBackend,)
    filterset_fields = {"status": ["exact"], "is_featured": ["exact"]}
    ordering = ("-start_date",)

    def get_serializer_class(self):
        if self.action == "list":
            return CampListSerializer
        return super().get_serializer_class()

    def get_queryset(self):
        # Restrict only the public API. The admin retains full historical access.
        queryset = super().get_queryset()
        if self.request.query_params.get("past", "").lower() == "true":
            return queryset.none()
        return queryset.filter(status=CampStatus.UPCOMING, end_date__gte=timezone.localdate())

    @action(detail=False, methods=["get"], url_path="featured")
    def featured(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset().filter(is_featured=True))[:3]
        serializer = CampListSerializer(queryset, many=True)
        return Response(serializer.data)
