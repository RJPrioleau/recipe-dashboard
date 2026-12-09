import os as _os
import re as _re
from pathlib import Path as _Path

from django.core.exceptions import ImproperlyConfigured as _ImproperlyConfigured

from .settings import *  # noqa: F403
from .settings import BASE_DIR, DATABASES as _LOCAL_DATABASES, SECRET_KEY as _LOCAL_SECRET_KEY


DEBUG = False

SECRET_KEY = _os.environ.get("RECIPE_DASHBOARD_SECRET_KEY", "")
if len(SECRET_KEY.strip()) < 50 or SECRET_KEY == _LOCAL_SECRET_KEY:
    raise _ImproperlyConfigured("Set RECIPE_DASHBOARD_SECRET_KEY to a separate production secret.")

_host = _os.environ.get("RECIPE_DASHBOARD_HOST", "").strip().lower()
if not _re.fullmatch(r"[a-z0-9-]+(?:\.[a-z0-9-]+)+", _host):
    raise _ImproperlyConfigured("Set RECIPE_DASHBOARD_HOST to the hosted hostname without a scheme or port.")

ALLOWED_HOSTS = [_host]
CSRF_TRUSTED_ORIGINS = [f"https://{_host}"]
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

# PythonAnywhere's Web tab must enforce HTTPS before requests reach Django.
# Leave redirects to the host so proxy TLS termination cannot cause a loop.
SECURE_SSL_REDIRECT = False

_database_path = _Path(_os.environ.get("RECIPE_DASHBOARD_DB_PATH", ""))
if not _database_path.is_absolute() or _database_path.resolve() == _LOCAL_DATABASES["default"]["NAME"].resolve():
    raise _ImproperlyConfigured("Set RECIPE_DASHBOARD_DB_PATH to an absolute path separate from the local database.")

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": _database_path,
    },
}

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
