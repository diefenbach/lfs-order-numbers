"""Settings for the add-on's tests: LFS with its required apps (lfs_order_numbers among them).

The tests run on SQLite by default. Set PGHOST (and PGPORT, PGUSER, PGPASSWORD as needed) to run them on PostgreSQL,
which the test for concurrent checkouts needs: SQLite has no row locks and serialises every write.
"""

import os

from lfs.settings import LFS_APPS

SECRET_KEY = "test-only"
ALLOWED_HOSTS = ["testserver"]
SITE_ID = 1
DEFAULT_AUTO_FIELD = "django.db.models.AutoField"
if os.environ.get("PGHOST"):
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": os.environ.get("PGDATABASE", "lfs_order_numbers"),
            "HOST": os.environ["PGHOST"],
            "PORT": os.environ.get("PGPORT", "5432"),
            "USER": os.environ.get("PGUSER", "postgres"),
            "PASSWORD": os.environ.get("PGPASSWORD", ""),
        }
    }
else:
    DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}}
CACHES = {"default": {"BACKEND": "django.core.cache.backends.dummy.DummyCache"}}
INSTALLED_APPS = LFS_APPS
ROOT_URLCONF = "lfs.core.urls"
STATIC_URL = "static/"
USE_TZ = True
LANGUAGE_CODE = "en"
