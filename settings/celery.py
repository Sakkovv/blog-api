import os
from pathlib import Path

from celery import Celery
from decouple import AutoConfig

BASE_DIR = Path(__file__).resolve().parent.parent
config = AutoConfig(search_path=BASE_DIR / "settings")
env_id = config("BLOG_ENV_ID", default="local")

os.environ.setdefault("DJANGO_SETTINGS_MODULE", f"settings.env.{env_id}")

app = Celery("blog_api")
app.config_from_object("django.con:settings", namespace="CELERY")
app.autodiscover_tasks