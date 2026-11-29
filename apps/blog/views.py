from django.core.cache import cache
from django.db.models import Q, QuerySet
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.exceptions import NotFound, PermissionDenied
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny, BasePermission, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.settings import api_settings
from rest_framework.viewsets import ViewSet

from apps.common.mixins import ViewHelperMixin

from .models import Category, Comment, Post, Tag
from .serializers import (
    CategorySerializer,
    CommentBodySerializer,
    CommentSerializer,
    PostReadSerializer,
    PostWriteSerializer,
    TagSerializer,
)
from .tasks import send_comment_notification_task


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
    def get_permissions(self) -> list[BasePermission]:
        if self.action in ("list", "retrieve"):
            return [AllowAny()]
        if self.action == "comments" and self.request.method == "GET":
            return [AllowAny()]
        return [IsAuthenticated()]

    @staticmethod
    def _get_base_queryset() -> QuerySet[Post]:
        return (
            Post.objects.select_related("author", "category")
            .prefetch_related("tags")
            .order_by("-created_at", "-id")
        )

    def _get_visible_queryset(self, request: Request) -> QuerySet[Post]:
        queryset = self._get_base_queryset()
        if request.user.is_authenticated:
            return queryset.filter(
                Q(status=Post.Status.PUBLISHED) | Q(author=request.user)
            )
        return queryset.filter(status=Post.Status.PUBLISHED)

    @staticmethod
    def _ensure_author(post: Post, request: Request) -> None:
        if post.author_id != request.user.id:
            raise PermissionDenied(
                detail="You do not have permission to modify this post."
            )

    def _paginate(
        self,
        queryset: QuerySet[Post],
        request: Request,
    ) -> Response:
        paginator_class = (
            api_settings.DEFAULT_PAGINATION_CLASS or PageNumberPagination
        )
        paginator = paginator_class()
        if getattr(paginator, "page_size", None) is None:
            paginator.page_size = 10

        page = paginator.paginate_queryset(queryset, request, view=self)
        if page is not None:
            serializer = PostReadSerializer(page, many=True)
            return paginator.get_paginated_response(serializer.data)

        serializer = PostReadSerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def list(self, request: Request) -> Response:
        queryset = self._get_visible_queryset(request)

        category_param = request.query_params.get("category")
        if category_param:
            if category_param.isdigit():
                queryset = queryset.filter(category_id=int(category_param))
            else:
                queryset = queryset.filter(category__slug=category_param)

        tag_param = request.query_params.get("tag")
        if tag_param:
            if tag_param.isdigit():
                queryset = queryset.filter(tags__id=int(tag_param))
            else:
                queryset = queryset.filter(tags__slug=tag_param)

        status_param = request.query_params.get("status")
        if status_param in (Post.Status.DRAFT, Post.Status.PUBLISHED):
            queryset = queryset.filter(status=status_param)

        search_param = request.query_params.get("search")
        if search_param:
            queryset = queryset.filter(
                Q(title__icontains=search_param)
                | Q(body__icontains=search_param)
            )

        return self._paginate(queryset.distinct(), request)

    def retrieve(self, request: Request, pk: str | None = None) -> Response:
        post = self.get_object_or_404(
            self._get_base_queryset(),
            pk=pk or "",
            detail="Post not found.",
        )
        if (
            post.status == Post.Status.DRAFT
            and post.author_id != getattr(request.user, "id", None)
        ):
            raise NotFound(detail="Post not found.")

        return Response(
            PostReadSerializer(post).data,
            status=status.HTTP_200_OK,
        )

    def create(self, request: Request) -> Response:
        serializer = PostWriteSerializer(data=request.data)
        self.get_validated_data(serializer)
        post = serializer.save(author=request.user)
        created_post = self._get_base_queryset().get(pk=post.pk)
        return Response(
            PostReadSerializer(created_post).data,
            status=status.HTTP_201_CREATED,
        )

    def update(self, request: Request, pk: str | None = None) -> Response:
        post = self.get_object_or_404(
            self._get_base_queryset(),
            pk=pk or "",
            detail="Post not found.",
        )
        self._ensure_author(post, request)
        serializer = PostWriteSerializer(
            post,
            data=request.data,
            partial=False,
        )
        self.get_validated_data(serializer)
        updated_post = serializer.save()
        refreshed_post = self._get_base_queryset().get(pk=updated_post.pk)
        return Response(
            PostReadSerializer(refreshed_post).data,
            status=status.HTTP_200_OK,
        )

    def partial_update(
        self,
        request: Request,
        pk: str | None = None,
    ) -> Response:
        post = self.get_object_or_404(
            self._get_base_queryset(),
            pk=pk or "",
            detail="Post not found.",
        )
        self._ensure_author(post, request)
        serializer = PostWriteSerializer(
            post,
            data=request.data,
            partial=True,
        )
        self.get_validated_data(serializer)
        updated_post = serializer.save()
        refreshed_post = self._get_base_queryset().get(pk=updated_post.pk)
        return Response(
            PostReadSerializer(refreshed_post).data,
            status=status.HTTP_200_OK,
        )

    def destroy(self, request: Request, pk: str | None = None) -> Response:
        post = self.get_object_or_404(
            self._get_base_queryset(),
            pk=pk or "",
            detail="Post not found.",
        )
        self._ensure_author(post, request)
        post.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(
        detail=True,
        methods=("get", "post"),
        url_path="comments",
    )
    def comments(self, request: Request, pk: str | None = None) -> Response:
        post = self.get_object_or_404(
            self._get_base_queryset(),
            pk=pk or "",
            detail="Post not found.",
        )
        if (
            post.status == Post.Status.DRAFT
            and post.author_id != getattr(request.user, "id", None)
        ):
            raise NotFound(detail="Post not found.")

        if request.method == "GET":
            queryset = (
                Comment.objects.filter(post=post)
                .select_related("author", "post")
                .order_by("created_at", "id")
            )
            return Response(
                CommentSerializer(queryset, many=True).data,
                status=status.HTTP_200_OK,
            )

        serializer = CommentBodySerializer(data=request.data)
        self.get_validated_data(serializer)
        comment = serializer.save(post=post, author=request.user)
        send_comment_notification_task.delay(comment.pk)
        created_comment = Comment.objects.select_related("author", "post").get(
            pk=comment.pk
        )
        return Response(
            CommentSerializer(created_comment).data,
            status=status.HTTP_201_CREATED,
        )


class CommentViewSet(ViewHelperMixin, ViewSet):
    def get_permissions(self) -> list[BasePermission]:
        if self.action in ("list", "retrieve"):
            return [AllowAny()]
        return [IsAuthenticated()]

    @staticmethod
    def _get_base_queryset() -> QuerySet[Comment]:
        return Comment.objects.select_related("author", "post").order_by(
            "created_at", "id"
        )

    def _get_visible_queryset(self, request: Request) -> QuerySet[Comment]:
        queryset = self._get_base_queryset()
        if request.user.is_authenticated:
            return queryset.filter(
                Q(post__status=Post.Status.PUBLISHED)
                | Q(post__author=request.user)
            )
        return queryset.filter(post__status=Post.Status.PUBLISHED)

    @staticmethod
    def _ensure_author(comment: Comment, request: Request) -> None:
        if comment.author_id != request.user.id:
            raise PermissionDenied(
                detail="You do not have permission to modify this comment."
            )

    def list(self, request: Request) -> Response:
        queryset = self._get_visible_queryset(request)
        post_param = request.query_params.get("post")
        if post_param and post_param.isdigit():
            queryset = queryset.filter(post_id=int(post_param))

        return Response(
            CommentSerializer(queryset, many=True).data,
            status=status.HTTP_200_OK,
        )

    def retrieve(self, request: Request, pk: str | None = None) -> Response:
        comment = self.get_object_or_404(
            self._get_visible_queryset(request),
            pk=pk or "",
            detail="Comment not found.",
        )
        return Response(
            CommentSerializer(comment).data,
            status=status.HTTP_200_OK,
        )

    def create(self, request: Request) -> Response:
        serializer = CommentSerializer(data=request.data)
        validated_data = self.get_validated_data(serializer)
        post: Post = validated_data["post"]

        if (
            post.status == Post.Status.DRAFT
            and post.author_id != request.user.id
        ):
            raise NotFound(detail="Post not found.")

        comment = serializer.save(author=request.user)
        send_comment_notification_task.delay(comment.pk)
        created_comment = self._get_base_queryset().get(pk=comment.pk)
        return Response(
            CommentSerializer(created_comment).data,
            status=status.HTTP_201_CREATED,
        )

    def update(self, request: Request, pk: str | None = None) -> Response:
        comment = self.get_object_or_404(
            self._get_base_queryset(),
            pk=pk or "",
            detail="Comment not found.",
        )
        self._ensure_author(comment, request)
        serializer = CommentBodySerializer(
            comment,
            data=request.data,
            partial=False,
        )
        self.get_validated_data(serializer)
        updated_comment = serializer.save()
        refreshed_comment = self._get_base_queryset().get(
            pk=updated_comment.pk
        )
        return Response(
            CommentSerializer(refreshed_comment).data,
            status=status.HTTP_200_OK,
        )

    def partial_update(
        self,
        request: Request,
        pk: str | None = None,
    ) -> Response:
        comment = self.get_object_or_404(
            self._get_base_queryset(),
            pk=pk or "",
            detail="Comment not found.",
        )
        self._ensure_author(comment, request)
        serializer = CommentBodySerializer(
            comment,
            data=request.data,
            partial=True,
        )
        self.get_validated_data(serializer)
        updated_comment = serializer.save()
        refreshed_comment = self._get_base_queryset().get(
            pk=updated_comment.pk
        )
        return Response(
            CommentSerializer(refreshed_comment).data,
            status=status.HTTP_200_OK,
        )

    def destroy(self, request: Request, pk: str | None = None) -> Response:
        comment = self.get_object_or_404(
            self._get_base_queryset(),
            pk=pk or "",
            detail="Comment not found.",
        )
        self._ensure_author(comment, request)
        comment.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)