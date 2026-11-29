from pathlib import Path

from decouple import AutoConfig

BASE_DIR = Path(__file__).resolve().parent.parent
SETTINGS_DIR = BASE_DIR / "settings"

config = AutoConfig(search_path=SETTINGS_DIR)


SECRET_KEY = config("BLOG_SECRET_KEY")
ENV_ID = config("BLOG_ENV_ID", default="local")
DEBUG = config("BLOG_DEBUG", cast=bool, default=False)

DB_NAME = config("BLOG_DB_NAME", default="blog_db")
DB_USER = config("BLOG_DB_USER", default="postgres")
DB_PASSWORD = config("BLOG_DB_PASSWORD", default="")
DB_HOST = config("BLOG_DB_HOST", default="localhost")
DB_PORT = config("BLOG_DB_PORT", default="5432")

REDIS_URL = config(
    "BLOG_REDIS_URL",
    default="redis://localhost:6379/0",
)
SEED_PASSWORD = config("SEED_PASSWORD", default="SeedPassword123!")