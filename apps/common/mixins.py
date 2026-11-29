from typing import Any, TypeVar

from django.db.models import Model, QuerySet
from rest_framework.exceptions import NotFound
from rest_framework.serializers import Serializer

ModelT = TypeVar("ModelT", bound=Model)

class ViewHelperMixin:
    def get_validated_data(self, serializer: Serializer) -> dict[str: Any]:
        serializer.is_valid(raise_exception=True)
        return serializer.validated_data

    def get_object_or_404(
            self,
            queryset: QuerySet[ModelT],
            pk: str | int,
            detail: str = "Not found.",
    ) -> ModelT:
        try:
            obj = queryset.filter(pk=pk).first()
        except (ValueError, TypeError) as exc:
            raise NotFound(detail=detail) from exc
        if obj is None:
            raise NotFound(detail=detail)
        return obj