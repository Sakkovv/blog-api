import os
import sys
from pathlib import Path

from decouple import AutoConfig


BASE_DIR = Path(__file__).resolve().parent
config = AutoConfig(search_path=BASE_DIR / "settings")

env_id = config("BLOG_ENV_ID", default="local")

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    f"settings.env.{env_id}",
)


def main() -> None:
    from django.core.management import execute_from_command_line

    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()