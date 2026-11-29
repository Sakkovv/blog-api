import random

from apps.auths.models import User
from django.core.management.base import BaseCommand
from django.utils.text import slugify

from apps.blog.models import Category, Comment, Post, Tag
from settings.conf import SEED_PASSWORD



SEED_USERS = [
    ("emily.johnson@example.com", "Emily", "Johnson", False),
    ("alex.smith@example.com", "Alex", "Smith", False),
    ("maria.garcia@example.com", "Maria", "Garcia", False),
    ("admin@example.com", "Admin", "User", True),
]
SEED_CATEGORIES = ["Django", "Python", "Databases", "DevOps", "Backend"]
SEED_TAGS = ["ORM", "REST", "Redis", "Celery", "Security", "Testing"]
PUBLISHED_POSTS_COUNT = 70
DRAFT_POSTS_COUNT = 5


def build_unique_slug(title: str) -> str:
    base_slug = slugify(title) or "post"
    slug = base_slug
    counter = 2
    while Post.objects.filter(slug=slug).exists():
        slug = f"{base_slug}-{counter}"
        counter += 1
    return slug


class Command(BaseCommand):
    help = "Populate database with initial users, categories, tags, posts and comments."

    def handle(self, *args: object, **options: object) -> None:
        users: list[User] = []
        for email, first_name, last_name, is_staff in SEED_USERS:
            user, created = User.objects.get_or_create(
                email=email,
                defaults={
                    "first_name": first_name,
                    "last_name": last_name,
                    "is_staff": is_staff,
                },
            )
            if created:
                user.set_password(SEED_PASSWORD)
                user.save(update_fields=["password"])
            users.append(user)

        categories = [
            Category.objects.get_or_create(
                slug=slugify(name),
                defaults={"name": name},
            )[0]
            for name in SEED_CATEGORIES
        ]

        tags = [
            Tag.objects.get_or_create(
                slug=slugify(name),
                defaults={"name": name},
            )[0]
            for name in SEED_TAGS
        ]

        if Post.objects.exists():
            self.stdout.write(self.style.WARNING("Posts already exist, skipping post seeding."))
            return

        for idx in range(1, PUBLISHED_POSTS_COUNT + 1):
            title = f"Engineering Guide #{idx}"
            post = Post.objects.create(
                author=random.choice(users),
                title=title,
                slug=build_unique_slug(title),
                body=f"Detailed technical notes for article #{idx}.",
                category=random.choice(categories + [None]),
                status=Post.Status.PUBLISHED,
            )
            post.tags.set(random.sample(tags, k=random.randint(1, 3)))

            for c_idx in range(random.randint(1, 3)):
                Comment.objects.create(
                    post=post,
                    author=random.choice(users),
                    body=f"Great explanation #{c_idx + 1} on post #{idx}!",
                )

        for idx in range(1, DRAFT_POSTS_COUNT + 1):
            title = f"Private Draft #{idx}"
            Post.objects.create(
                author=users[idx % len(users)],
                title=title,
                slug=build_unique_slug(title),
                body=f"Work in progress draft #{idx}.",
                category=categories[0],
                status=Post.Status.DRAFT,
            )

        self.stdout.write(self.style.SUCCESS("Database seeded successfully."))