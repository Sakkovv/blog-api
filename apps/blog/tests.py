from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Category, Comment, Post, Tag

User = get_user_model()


class BlogAPITestCase(APITestCase):
    def setUp(self) -> None:
        self.user = User.objects.create_user(
            email="bloguser@example.com",
            password="StrongPassword123",
            first_name="Blog",
            last_name="User",
        )

        self.client.force_authenticate(user=self.user)

    def test_create_category(self) -> None:
        url = reverse("category-list")
        data = {
            "name": "Programming",
            "slug": "programming",
        }

        response = self.client.post(
            url,
            data,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )
        self.assertEqual(response.data["name"], "Programming")

    def test_create_tag(self) -> None:
        url = reverse("tag-list")
        data = {
            "name": "Django",
            "slug": "django",
        }

        response = self.client.post(
            url,
            data,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )
        self.assertEqual(response.data["name"], "Django")

    def test_create_post_assigns_author(self) -> None:
        url = reverse("post-list")
        data = {
            "title": "Test Post",
            "slug": "test-post",
            "body": "Test post body.",
            "status": "published",
        }

        response = self.client.post(
            url,
            data,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )
        self.assertEqual(response.data["author"], self.user.id)

        post = Post.objects.get(id=response.data["id"])
        self.assertEqual(post.author, self.user)

    def test_create_comment_assigns_author(self) -> None:
        post = Post.objects.create(
            author=self.user,
            title="Test Post",
            slug="test-post",
            body="Test post body.",
            status="published",
        )

        url = reverse("comment-list")
        data = {
            "post": post.id,
            "body": "Test comment.",
        }

        response = self.client.post(
            url,
            data,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )
        self.assertEqual(response.data["author"], self.user.id)

        comment = Comment.objects.get(id=response.data["id"])
        self.assertEqual(comment.author, self.user)

    def test_list_posts(self) -> None:
        Post.objects.create(
            author=self.user,
            title="Test Post",
            slug="test-post",
            body="Test post body.",
            status="published",
        )

        url = reverse("post-list")
        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(len(response.data), 1)

    def test_unauthenticated_user_cannot_create_post(self) -> None:
        self.client.force_authenticate(user=None)

        url = reverse("post-list")
        data = {
            "title": "Unauthorized Post",
            "slug": "unauthorized-post",
            "body": "Should not be created.",
            "status": "published",
        }

        response = self.client.post(
            url,
            data,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )


class BlogModelTestCase(APITestCase):
    def setUp(self) -> None:
        self.user = User.objects.create_user(
            email="modeluser@example.com",
            password="StrongPassword123",
            first_name="Model",
            last_name="User",
        )

    def test_category_str(self) -> None:
        category = Category.objects.create(
            name="Programming",
            slug="programming",
        )

        self.assertEqual(str(category), "Programming")

    def test_tag_str(self) -> None:
        tag = Tag.objects.create(
            name="Django",
            slug="django",
        )

        self.assertEqual(str(tag), "Django")

    def test_post_str(self) -> None:
        post = Post.objects.create(
            author=self.user,
            title="Test Post",
            slug="test-post",
            body="Test body.",
        )

        self.assertEqual(str(post), "Test Post")
