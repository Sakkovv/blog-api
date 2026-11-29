from django.core.cache import cache
from rest_framework import status
from rest_framework.permissions import AllowAny, BasePermission, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet

from apps.common.mixins import ViewHelperMixin

from .models import Category, Tag
from .serializers import CategorySerializer, TagSerializer


class CategoryViewSet(ViewHelperMixin, ViewSet):
    CACHE_TTL = 300
    LIST_CACHE_KEY = "blog:categories:list"

    @staticmethod
    def _detail_cache_key(pk: str | int) -> str:
        return f"blog:categories:detail:{pk}"

    def get_permissions(self) -> list[BasePermission]:
        if self.action in ("list", "retrieve"):
            return [AllowAny()]
        return [IsAuthenticated()]

    def list(self, request: Request) -> Response:
        cached_data = cache.get(self.LIST_CACHE_KEY)
        if cached_data is not None:
            return Response(cached_data, status=status.HTTP_200_OK)

        queryset = Category.objects.order_by("id")
        data = CategorySerializer(queryset, many=True).data
        cache.set(self.LIST_CACHE_KEY, data, timeout=self.CACHE_TTL)
        return Response(data, status=status.HTTP_200_OK)

    def retrieve(self, request: Request, pk: str | None = None) -> Response:
        cache_key = self._detail_cache_key(pk or "")
        cached_data = cache.get(cache_key)
        if cached_data is not None:
            return Response(cached_data, status=status.HTTP_200_OK)

        category = self.get_object_or_404(
            Category.objects.all(),
            pk=pk or "",
            detail="Category not found.",
        )
        data = CategorySerializer(category).data
        cache.set(cache_key, data, timeout=self.CACHE_TTL)
        return Response(data, status=status.HTTP_200_OK)

    def create(self, request: Request) -> Response:
        serializer = CategorySerializer(data=request.data)
        self.get_validated_data(serializer)
        category = serializer.save()
        cache.delete(self.LIST_CACHE_KEY)
        return Response(
            CategorySerializer(category).data,
            status=status.HTTP_201_CREATED,
        )

    def update(self, request: Request, pk: str | None = None) -> Response:
        category = self.get_object_or_404(
            Category.objects.all(),
            pk=pk or "",
            detail="Category not found.",
        )
        serializer = CategorySerializer(
            category,
            data=request.data,
            partial=False,
        )
        self.get_validated_data(serializer)
        updated_category = serializer.save()
        cache.delete_many(
            [self.LIST_CACHE_KEY, self._detail_cache_key(category.pk)]
        )
        return Response(
            CategorySerializer(updated_category).data,
            status=status.HTTP_200_OK,
        )

    def partial_update(
        self,
        request: Request,
        pk: str | None = None,
    ) -> Response:
        category = self.get_object_or_404(
            Category.objects.all(),
            pk=pk or "",
            detail="Category not found.",
        )
        serializer = CategorySerializer(
            category,
            data=request.data,
            partial=True,
        )
        self.get_validated_data(serializer)
        updated_category = serializer.save()
        cache.delete_many(
            [self.LIST_CACHE_KEY, self._detail_cache_key(category.pk)]
        )
        return Response(
            CategorySerializer(updated_category).data,
            status=status.HTTP_200_OK,
        )

    def destroy(self, request: Request, pk: str | None = None) -> Response:
        category = self.get_object_or_404(
            Category.objects.all(),
            pk=pk or "",
            detail="Category not found.",
        )
        category_pk = category.pk
        category.delete()
        cache.delete_many(
            [self.LIST_CACHE_KEY, self._detail_cache_key(category_pk)]
        )
        return Response(status=status.HTTP_204_NO_CONTENT)


class TagViewSet(ViewHelperMixin, ViewSet):
    CACHE_TTL = 300
    LIST_CACHE_KEY = "blog:tags:list"

    @staticmethod
    def _detail_cache_key(pk: str | int) -> str:
        return f"blog:tags:detail:{pk}"

    def get_permissions(self) -> list[BasePermission]:
        if self.action in ("list", "retrieve"):
            return [AllowAny()]
        return [IsAuthenticated()]

    def list(self, request: Request) -> Response:
        cached_data = cache.get(self.LIST_CACHE_KEY)
        if cached_data is not None:
            return Response(cached_data, status=status.HTTP_200_OK)

        queryset = Tag.objects.order_by("id")
        data = TagSerializer(queryset, many=True).data
        cache.set(self.LIST_CACHE_KEY, data, timeout=self.CACHE_TTL)
        return Response(data, status=status.HTTP_200_OK)

    def retrieve(self, request: Request, pk: str | None = None) -> Response:
        cache_key = self._detail_cache_key(pk or "")
        cached_data = cache.get(cache_key)
        if cached_data is not None:
            return Response(cached_data, status=status.HTTP_200_OK)

        tag = self.get_object_or_404(
            Tag.objects.all(),
            pk=pk or "",
            detail="Tag not found.",
        )
        data = TagSerializer(tag).data
        cache.set(cache_key, data, timeout=self.CACHE_TTL)
        return Response(data, status=status.HTTP_200_OK)

    def create(self, request: Request) -> Response:
        serializer = TagSerializer(data=request.data)
        self.get_validated_data(serializer)
        tag = serializer.save()
        cache.delete(self.LIST_CACHE_KEY)
        return Response(
            TagSerializer(tag).data,
            status=status.HTTP_201_CREATED,
        )

    def update(self, request: Request, pk: str | None = None) -> Response:
        tag = self.get_object_or_404(
            Tag.objects.all(),
            pk=pk or "",
            detail="Tag not found.",
        )
        serializer = TagSerializer(
            tag,
            data=request.data,
            partial=False,
        )
        self.get_validated_data(serializer)
        updated_tag = serializer.save()
        cache.delete_many(
            [self.LIST_CACHE_KEY, self._detail_cache_key(tag.pk)]
        )
        return Response(
            TagSerializer(updated_tag).data,
            status=status.HTTP_200_OK,
        )

    def partial_update(
        self,
        request: Request,
        pk: str | None = None,
    ) -> Response:
        tag = self.get_object_or_404(
            Tag.objects.all(),
            pk=pk or "",
            detail="Tag not found.",
        )
        serializer = TagSerializer(
            tag,
            data=request.data,
            partial=True,
        )
        self.get_validated_data(serializer)
        updated_tag = serializer.save()
        cache.delete_many(
            [self.LIST_CACHE_KEY, self._detail_cache_key(tag.pk)]
        )
        return Response(
            TagSerializer(updated_tag).data,
            status=status.HTTP_200_OK,
        )

    def destroy(self, request: Request, pk: str | None = None) -> Response:
        tag = self.get_object_or_404(
            Tag.objects.all(),
            pk=pk or "",
            detail="Tag not found.",
        )
        tag_pk = tag.pk
        tag.delete()
        cache.delete_many(
            [self.LIST_CACHE_KEY, self._detail_cache_key(tag_pk)]
        )
        return Response(status=status.HTTP_204_NO_CONTENT)


class PostViewSet(ViewHelperMixin, ViewSet):
    pass


class CommentViewSet(ViewHelperMixin, ViewSet):
    pass