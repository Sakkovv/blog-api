from typing import Any

from django.utils.text import slugify
from rest_framework import serializers

from .models import Category, Tag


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