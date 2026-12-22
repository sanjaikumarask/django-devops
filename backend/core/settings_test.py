"""
Isolated Django settings for automated testing.

Never use this module for application deployment.
"""

import os
from pathlib import Path
from tempfile import gettempdir

from django.core.exceptions import ImproperlyConfigured


# Require explicit activation of the isolated environment.

if os.environ.get("DEVOPS_TEST_MODE") != "1":
    raise ImproperlyConfigured(
        "Test settings require DEVOPS_TEST_MODE=1"
    )


from .settings import *  # noqa: F403,E402


# ---------------------------------------------------------
# Application security
# ---------------------------------------------------------

DEBUG = False

SECRET_KEY = "django-insecure-isolated-testing-only-not-for-deployment"

ALLOWED_HOSTS = [
    "localhost",
    "127.0.0.1",
    "testserver",
]

CORS_ALLOW_ALL_ORIGINS = False

CORS_ALLOWED_ORIGINS = [
    "http://localhost",
]

CSRF_TRUSTED_ORIGINS = [
    "http://localhost",
]

SECURE_SSL_REDIRECT = False

SESSION_COOKIE_SECURE = False

CSRF_COOKIE_SECURE = False

SECURE_HSTS_SECONDS = 0


# ---------------------------------------------------------
# Dedicated PostgreSQL database
# ---------------------------------------------------------

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": "ecommerce_test",
        "USER": "test_user",
        "PASSWORD": "test_only_password",
        "HOST": "test-db",
        "PORT": "5432",
        "CONN_MAX_AGE": 0,
        "TEST": {
            "NAME": "test_ecommerce",
        },
        "OPTIONS": {
            "connect_timeout": 5,
        },
    }
}


# ---------------------------------------------------------
# Cache and Redis
# ---------------------------------------------------------

REDIS_HOST = "test-redis"

REDIS_PORT = 6379

REDIS_URL = "redis://test-redis:6379/0"

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "isolated-ecommerce-tests",
    }
}


# ---------------------------------------------------------
# WebSocket channel layer
# ---------------------------------------------------------

CHANNEL_LAYERS = {
    "default": {
        "BACKEND": "channels.layers.InMemoryChannelLayer",
    }
}


# ---------------------------------------------------------
# Email isolation
# ---------------------------------------------------------

EMAIL_BACKEND = (
    "django.core.mail.backends.locmem.EmailBackend"
)

EMAIL_HOST = "localhost"

EMAIL_HOST_USER = ""

EMAIL_HOST_PASSWORD = ""

EMAIL_USE_TLS = False

EMAIL_USE_SSL = False


# ---------------------------------------------------------
# Temporary local storage
# ---------------------------------------------------------

TEST_FILE_ROOT = Path(gettempdir()) / "ecommerce-tests"

MEDIA_ROOT = TEST_FILE_ROOT / "media"

STATIC_ROOT = TEST_FILE_ROOT / "static"

MEDIA_URL = "/media/"

STORAGES = {
    "default": {
        "BACKEND": (
            "django.core.files.storage.FileSystemStorage"
        ),
    },
    "staticfiles": {
        "BACKEND": (
            "django.contrib.staticfiles.storage.StaticFilesStorage"
        ),
    },
}


# ---------------------------------------------------------
# Celery isolation
# ---------------------------------------------------------

CELERY_BROKER_URL = "memory://"

CELERY_RESULT_BACKEND = "cache+memory://"

CELERY_TASK_ALWAYS_EAGER = False

CELERY_TASK_EAGER_PROPAGATES = True


# ---------------------------------------------------------
# External service isolation
# ---------------------------------------------------------

KAFKA_BROKER_URL = "127.0.0.1:1"

RAZORPAY_KEY_ID = "rzp_test_dummy"

RAZORPAY_KEY_SECRET = "test-only-secret"

RAZORPAY_WEBHOOK_SECRET = "test-only-webhook-secret"

SHIPROCKET_ENABLED = False

SHIPROCKET_TEST_MODE = True

SHIPROCKET_EMAIL = "test@example.invalid"

SHIPROCKET_PASSWORD = "test-only-password"

SHIPROCKET_BASE_URL = "http://127.0.0.1:1"

SHIPROCKET_WEBHOOK_SECRET = "test-only-webhook-secret"

SHIPPING_MODE = "MOCK"


# ---------------------------------------------------------
# Faster password hashing during automated tests
# ---------------------------------------------------------

PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.MD5PasswordHasher",
]
