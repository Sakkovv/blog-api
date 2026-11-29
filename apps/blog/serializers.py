from typing import Any

from django.utils.text import slugify
from rest_framework import serializers

from apps.auths.serializers import UserProfileSerializer

from .models import Category, Comment, Post, Tag


class CategorySerializer(serializers.ModelSerializer):
    slug = serializers.SlugField(required=False, allow_blank=True)

    class Meta:
        model = Category
        fields = (
            "id",
            "name",
            "slug",
        )
        read_only_fields = ("id",)

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        name = attrs.get("name", getattr(self.instance, "name", ""))
        raw_slug = attrs.get("slug")

        if raw_slug is not None:
            resolved_slug = slugify(raw_slug)
        elif self.instance is None:
            resolved_slug = slugify(name)
        else:
            resolved_slug = self.instance.slug

        if not resolved_slug:
            raise serializers.ValidationError(
                {"slug": "Could not generate a valid slug."}
            )

        queryset = Category.objects.filter(slug=resolved_slug)
        if self.instance is not None:
            queryset = queryset.exclude(pk=self.instance.pk)
        if queryset.exists():
            raise serializers.ValidationError(
                {"slug": "Category with this slug already exists."}
            )

        attrs["slug"] = resolved_slug
        return attrs


class TagSerializer(serializers.ModelSerializer):
    slug = serializers.SlugField(required=False, allow_blank=True)

    class Meta:
        model = Tag
        fields = (
            "id",
            "name",
            "slug",
        )
        read_only_fields = ("id",)

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        name = attrs.get("name", getattr(self.instance, "name", ""))
        raw_slug = attrs.get("slug")

        if raw_slug is not None:
            resolved_slug = slugify(raw_slug)
        elif self.instance is None:
            resolved_slug = slugify(name)
        else:
            resolved_slug = self.instance.slug

        if not resolved_slug:
            raise serializers.ValidationError(
                {"slug": "Could not generate a valid slug."}
            )

        queryset = Tag.objects.filter(slug=resolved_slug)
        if self.instance is not None:
            queryset = queryset.exclude(pk=self.instance.pk)
        if queryset.exists():
            raise serializers.ValidationError(
                {"slug": "Tag with this slug already exists."}
            )

        attrs["slug"] = resolved_slug
        return attrs

class PostReadSerializer(serializers.ModelSerializer):
    author = UserProfileSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)

    class Meta:
        model = Post
        fields = (
            "id",
            "author",
            "title",
            "slug",
            "body",
            "category",
            "tags",
            "status",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields

class PostWriteSerializer(serializers.ModelSerializer):
    slug = serializers.SlugField(required=False, allow_blank=True)
    category = serializers.PrimaryKeyRelatedField(
        queryset = Category.objects.all(),
        required=False,
        allow_null=True,
    )
    tags = serializers.PrimaryKeyRelatedField(
        queryset=Tag.objects.all(),
        many=True,
        required=False,
    )
    class Meta:
        model = Post
        fields = (
            "id",
            "title",
            "slug",
            "body",
            "category",
            "tags",
            "status",
        )
        read_only_fields = ("id",)

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        title = attrs.get("title", getattr(self.instance, "title", ""))
        raw_slug = attrs.get("slug")

        if raw_slug is not None:
            resolved_slug = slugify(raw_slug)
        elif self.instance is None:
            resolved_slug = slugify(title)
        else:
            resolved_slug = self.instance.slug

        if not resolved_slug:
            raise serializers.ValidationError(
                {"slug": "Could not generate a valid slug."}
            )
        queryset = Post.objects.filter(slug=resolved_slug)
        if self.instance is not None:
            queryset = queryset.exclude(pk=self.instance.pk)
        if queryset.exists():
            raise serializers.ValidationError(
                {"slug": "Post with this slug already exists."}
            )
        attrs["slug"] = resolved_slug
        return attrs
class CommentSerializer(serializers.ModelSerializer):
    author = UserProfileSerializer(read_only=True)
    post = serializers.PrimaryKeyRelatedField(queryset=Post.objects.all())

    class Meta:
        model = Comment
        fields = (
            "id",
            "post",
            "author",
            "body",
            "created_at",
        )
        read_only_fields = (
            "id",
            "author",
            "created_at",
        )
class CommentBodySerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = ("body",)