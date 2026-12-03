"""Vercel build step: apply migrations and ensure the admin user exists.

Runs after dependencies are installed (see [tool.vercel.scripts] in pyproject.toml).
Migrations use the unpooled Neon connection because PgBouncer's transaction
pooling doesn't support everything Django's migration executor does.
"""
import os
import subprocess
import sys


def manage(*args: str, env: dict) -> None:
    subprocess.run([sys.executable, "manage.py", *args], check=True, env=env)


def main() -> None:
    database_url = os.getenv("DATABASE_URL_UNPOOLED") or os.getenv("DATABASE_URL")
    if not database_url:
        print("No DATABASE_URL configured; skipping migrations and admin setup.")
        return

    env = {**os.environ, "DATABASE_URL": database_url}
    manage("migrate", "--noinput", env=env)
    manage("ensure_superuser", env=env)


if __name__ == "__main__":
    main()
