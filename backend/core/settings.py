from pathlib import Path
from decouple import config
from datetime import timedelta

BASE_DIR = Path(__file__).resolve().parent.parent

# ===================================================
# CORE
# ===================================================
SECRET_KEY = config("SECRET_KEY", default="dev-secret-key")
DEBUG = config("DEBUG", default=False, cast=bool)

ALLOWED_HOSTS = [
    value.strip()
    for value in config(
        "ALLOWED_HOSTS",
        default="localhost,127.0.0.1"
    ).split(",")
    if value.strip()
]


SITE_ID = 1

# ===================================================
# INSTALLED APPS
# ===================================================
INSTALLED_APPS = [
    # Django
    "jazzmin",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sites",

    # Third-party
    "rest_framework",
    "rest_framework.authtoken",
    "rest_framework_simplejwt",
    "rest_framework_simplejwt.token_blacklist",
    "corsheaders",
    "channels",
    "storages",
    "dj_rest_auth",
    "dj_rest_auth.registration",

    # Allauth
    "allauth",
    "allauth.account",
    "allauth.socialaccount",
    "allauth.socialaccount.providers.google",
    "allauth.socialaccount.providers.facebook",

    # Internal apps
    "apps.products",
    "apps.cart",
    "apps.orders",
    "apps.payments",
    "apps.billing",
    "apps.reviews",
    "apps.support",
    "apps.notifications",
    "apps.analytics",
    "apps.wishlist",
    "apps.addresses",
    "apps.coupons",
    "apps.promotions",
    "apps.inventory",
    "apps.adminpanel_api",
    "apps.shipping.apps.ShippingConfig",
    "apps.accounts",
    "apps.vendors",
    "apps.vendor_panel",
    "apps.ledger",



    "django_extensions",


]

# settings.py

# ===================================================
# JAZZMIN (CLEAN + ECOMMERCE-FOCUSED)
# ===================================================

JAZZMIN_SETTINGS = {
    # -------------------------------------------------
    # Branding
    # -------------------------------------------------
    "site_title": "Ecommerce Admin",
    "site_header": "Ecommerce Control Panel",
    "site_brand": "ECOMMERCE",
    "site_logo": None,
    "login_logo": None,
    "welcome_sign": "Admin Dashboard",
    "copyright": "ECOMMERCE",

    # -------------------------------------------------
    # Search
    # -------------------------------------------------
    "search_model": [
        "auth.User",
        "products.Product",
        "orders.Order",
    ],

    # -------------------------------------------------
    # Top Menu
    # -------------------------------------------------
    "topmenu_links": [
        {"name": "Dashboard", "url": "admin:index"},
        {"model": "orders.Order"},
        {"model": "products.Product"},
        {"model": "auth.User"},
    ],

    # -------------------------------------------------
    # Sidebar
    # -------------------------------------------------
    "show_sidebar": True,
    "navigation_expanded": True,

    # IMPORTANT: control order — stop Django chaos
    "order_with_respect_to": [
        "orders",
        "products",
        "inventory",
        "reviews",
        "shipping",
        "billing",
        "payments",
        "accounts",
        "users",
    ],

    # Hide framework garbage (this fixes your screenshot)
    "hide_apps": [
        "sites",
        "authtoken",
        "socialaccount",
        "account",
        "adminpanel_api",
    ],

    # -------------------------------------------------
    # Icons (business-first)
    # -------------------------------------------------
    "icons": {
        # Core
        "auth": "fas fa-users",
        "auth.user": "fas fa-user",
        "auth.group": "fas fa-users-cog",

        # Ecommerce
        "products": "fas fa-box",
        "products.product": "fas fa-box-open",
        "orders": "fas fa-shopping-cart",
        "orders.order": "fas fa-receipt",
        "inventory": "fas fa-warehouse",
        "inventory.inventory": "fas fa-boxes",
        "reviews": "fas fa-star",
        "shipping": "fas fa-truck",
        "billing": "fas fa-file-invoice-dollar",
        "payments": "fas fa-credit-card",

        # Support / Analytics
        "support": "fas fa-headset",
        "analytics": "fas fa-chart-line",
        "notifications": "fas fa-bell",
    },

    # -------------------------------------------------
    # Dashboard cleanup
    # -------------------------------------------------
    "show_dashboard_actions": False,
    "show_ui_builder": False,
}


JAZZMIN_UI_TWEAKS = {
    # Theme (clean high-contrast light theme so headings/cards stay legible)
    "theme": "flatly",

    # Navbar
    "navbar": "navbar-dark",
    "navbar_fixed": True,

    # Sidebar
    "sidebar": "sidebar-dark-primary",
    "sidebar_fixed": True,
    "sidebar_nav_compact_style": True,
    "sidebar_nav_child_indent": False,

    # Accent
    "accent": "accent-primary",

    # Text sizing
    "navbar_small_text": False,
    "footer_small_text": True,
    "body_small_text": False,
    "brand_small_text": False,

    # Buttons
    "button_classes": {
        "primary": "btn btn-info",
        "secondary": "btn btn-secondary",
        "success": "btn btn-success",
        "warning": "btn btn-warning",
        "danger": "btn btn-danger",
        "info": "btn btn-info",
    },
}


# ===================================================
# AUTH
# ===================================================
AUTHENTICATION_BACKENDS = [
    "django.contrib.auth.backends.ModelBackend",
    "allauth.account.auth_backends.AuthenticationBackend",
]

ACCOUNT_EMAIL_REQUIRED = True
ACCOUNT_USERNAME_REQUIRED = False
ACCOUNT_AUTHENTICATION_METHOD = "email"
ACCOUNT_USER_MODEL_USERNAME_FIELD = None
ACCOUNT_EMAIL_VERIFICATION = "optional"

LOGIN_REDIRECT_URL = "/auth/success/"
LOGOUT_REDIRECT_URL = "/"

# ===================================================
# MIDDLEWARE (ORDER MATTERS)
# ===================================================
MIDDLEWARE = [
    "core.health_middleware.HealthCheckMiddleware",  # ALB checks use the task IP as Host
    "corsheaders.middleware.CorsMiddleware",  # MUST BE FIRST
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "allauth.account.middleware.AccountMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "core.urls"
ASGI_APPLICATION = "core.asgi.application"
WSGI_APPLICATION = "core.wsgi.application"

# ===================================================
# DATABASE
# ===================================================
DATABASES = {
    "default": {
        "ENGINE": config("DB_ENGINE", default="django.db.backends.postgresql"),
        "NAME": config("POSTGRES_DB", default="ecommerce"),
        "USER": config("POSTGRES_USER", default="ecommerce"),
        "PASSWORD": config("POSTGRES_PASSWORD", default="ecommerce"),
        "HOST": config("POSTGRES_HOST", default="db"),
        "PORT": config("POSTGRES_PORT", default="5432"),
    }
}

# ===================================================
# TEMPLATES
# ===================================================
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

# ===================================================
# CHANNELS / REDIS
# ===================================================
REDIS_HOST = config("REDIS_HOST", default="redis")
REDIS_URL = f"redis://{REDIS_HOST}:6379/0"

CHANNEL_LAYERS = {
    "default": {
        "BACKEND": "channels_redis.core.RedisChannelLayer",
        "CONFIG": {"hosts": [(REDIS_HOST, 6379)]},
    }
}

# ===================================================
# REST / JWT
# ===================================================
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "apps.common.utils.OptionalJWTAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.AllowAny",
    ],
}

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=30),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=1),
    "AUTH_HEADER_TYPES": ("Bearer",),
    "USER_ID_FIELD": "id",
    "USER_ID_CLAIM": "user_id",
    "TOKEN_OBTAIN_SERIALIZER": "apps.accounts.serializers.MyTokenObtainPairSerializer",
}
# ===================================================
# CORS / CSRF (FIXED CORRECTLY)
# ===================================================
CORS_ALLOW_ALL_ORIGINS = config(
    "CORS_ALLOW_ALL_ORIGINS",
    default=False,
    cast=bool
)

CORS_ALLOWED_ORIGINS = [
    value.strip()
    for value in config(
        "CORS_ALLOWED_ORIGINS",
        default="http://localhost,http://127.0.0.1"
    ).split(",")
    if value.strip()
]

CORS_ALLOW_CREDENTIALS = True

CORS_ALLOW_HEADERS = [
    "authorization",
    "content-type",
    "accept",
    "origin",
    "user-agent",
    "x-csrftoken",
    "x-requested-with",
    "x-guest-id",   # 🔥 ADD THIS
]


CORS_ALLOW_METHODS = [
    "GET",
    "POST",
    "PUT",
    "PATCH",
    "DELETE",
    "OPTIONS",
]

CSRF_TRUSTED_ORIGINS = [
    value.strip()
    for value in config(
        "CSRF_TRUSTED_ORIGINS",
        default="http://localhost,http://127.0.0.1"
    ).split(",")
    if value.strip()
]

# ===================================================
# EMAIL
# ===================================================
EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = config("EMAIL_HOST", default="smtp.gmail.com")
EMAIL_PORT = config("EMAIL_PORT", cast=int, default=587)
EMAIL_USE_TLS = config("EMAIL_USE_TLS", cast=bool, default=True)
EMAIL_HOST_USER = config("EMAIL_HOST_USER", default="")
EMAIL_HOST_PASSWORD = config("EMAIL_HOST_PASSWORD", default="")
DEFAULT_FROM_EMAIL = EMAIL_HOST_USER

# ===================================================
# RAZORPAY
# ===================================================
RAZORPAY_KEY_ID = config("RAZORPAY_KEY_ID", default="")
RAZORPAY_KEY_SECRET = config("RAZORPAY_KEY_SECRET", default="")
RAZORPAY_WEBHOOK_SECRET = config("RAZORPAY_WEBHOOK_SECRET", default="")

# ===================================================
# STATIC
# ===================================================
STATIC_URL = "/static/"
STATIC_ROOT = "/app/staticfiles"


# ===================================================
# MEDIA / MINIO (LOCAL + DOCKER SAFE)
# ===================================================
MEDIA_URL = "/media/"  # still required by Django

STORAGES = {
    "default": {
        "BACKEND": "storages.backends.s3boto3.S3Boto3Storage",
        "OPTIONS": {
            "access_key": config("MINIO_ROOT_USER", default="minioadmin"),
            "secret_key": config("MINIO_ROOT_PASSWORD", default="minioadmin"),
            "bucket_name": config("MINIO_BUCKET", default="ecommerce"),
            "endpoint_url": config("MINIO_ENDPOINT_URL", default="http://minio:9000"),
            "use_ssl": False,
            "verify": False,
        },
    },
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
}



AWS_S3_REGION_NAME = "us-east-1"
AWS_QUERYSTRING_AUTH = False
AWS_DEFAULT_ACL = None





# ===================================================
# OAUTH / FRONTEND
# ===================================================
FRONTEND_URL = config("FRONTEND_URL", default="https://localhost")

FB_CLIENT_ID = config("FB_CLIENT_ID", default="")
FB_CLIENT_SECRET = config("FB_CLIENT_SECRET", default="")
FB_REDIRECT_URI = config(
    "FB_REDIRECT_URI",
    default="https://localhost/api/auth/oauth/facebook/callback/",
)

GOOGLE_CLIENT_ID = config("GOOGLE_CLIENT_ID", default="")
GOOGLE_CLIENT_SECRET = config("GOOGLE_CLIENT_SECRET", default="")
GOOGLE_REDIRECT_URI = config(
    "GOOGLE_REDIRECT_URI",
    default="https://localhost/api/auth/oauth/google/callback/",
)

# ===================================================
# PROXY / HTTPS
# ===================================================
PASSWORD_RESET_CONFIRM_URL = "api/password-reset/confirm/{{uid}}/{{token}}/"
USE_X_FORWARDED_HOST = False

ALLOWED_REDIRECT_HOSTS = ["stylehub"]

# ===================================================
# SHIPROCKET (PRODUCTION-SAFE DEFAULTS)
# ===================================================

SHIPROCKET_ENABLED = config(
    "SHIPROCKET_ENABLED",
    default=False,          # 🚨 REAL shipping OFF by default
    cast=bool,
)

SHIPROCKET_TEST_MODE = config(
    "SHIPROCKET_TEST_MODE",
    default=False,           # ✅ Safe test posture by default
    cast=bool,
)

SHIPROCKET_EMAIL = config(
    "SHIPROCKET_EMAIL",
    default="",
)

SHIPROCKET_PASSWORD = config(
    "SHIPROCKET_PASSWORD",
    default="",
)

SHIPROCKET_BASE_URL = config(
    "SHIPROCKET_BASE_URL",
    default="https://apiv2.shiprocket.in/v1/external",
)

SHIPROCKET_WEBHOOK_SECRET = config(
    "SHIPROCKET_WEBHOOK_SECRET",
    default="",
)


SHIPPING_MODE = config("SHIPPING_MODE", default="LIVE")

# ===================================================
# DEFAULT
# ===================================================
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

PUBLIC_BASE_URL = "http://192.169.1.137:8000"

CELERY_BROKER_URL = REDIS_URL
CELERY_RESULT_BACKEND = f"redis://{REDIS_HOST}:6379/1"

CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = "Asia/Kolkata"



# DEVOPS ENVIRONMENT SECURITY SETTINGS

SECURE_SSL_REDIRECT = config(
    "SECURE_SSL_REDIRECT",
    default=False,
    cast=bool
)

SESSION_COOKIE_SECURE = config(
    "SESSION_COOKIE_SECURE",
    default=False,
    cast=bool
)

CSRF_COOKIE_SECURE = config(
    "CSRF_COOKIE_SECURE",
    default=False,
    cast=bool
)

SECURE_HSTS_SECONDS = config(
    "SECURE_HSTS_SECONDS",
    default=0,
    cast=int
)

SECURE_HSTS_INCLUDE_SUBDOMAINS = config(
    "SECURE_HSTS_INCLUDE_SUBDOMAINS",
    default=False,
    cast=bool
)

SECURE_HSTS_PRELOAD = config(
    "SECURE_HSTS_PRELOAD",
    default=False,
    cast=bool
)
