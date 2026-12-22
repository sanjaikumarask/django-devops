from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.http import HttpResponse
from django.contrib.auth import views as auth_views
from apps.accounts.views_password import custom_password_reset_confirm

from rest_framework_simplejwt.views import (
    TokenRefreshView,
)
from apps.accounts.views_login import MyTokenObtainPairView

from apps.common.views import health


def home(request):
    return HttpResponse(
        "ECOMMERCE API is running",
        content_type="text/plain",
    )


urlpatterns = [
    # =======================
    # ROOT
    # =======================
    path("", home),

    # =======================
    # DJANGO ADMIN
    # =======================
    path("admin/", admin.site.urls),

    # =======================
    # HEALTH
    # =======================
    path("api/health/", health),

    # =======================
    # AUTH / JWT
    # =======================
    path("api/auth/", include(("apps.accounts.urls", "accounts"), namespace="auth")),
    path("api/token/", MyTokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("api/accounts/", include(("apps.accounts.urls", "accounts"), namespace="accounts")),

    # =======================
    # CUSTOMER / PUBLIC
    # =======================
    # Note: Specific paths before generic "api/"
    path("api/cart/", include("apps.cart.urls")),
    path("api/wishlist/", include("apps.wishlist.urls")),
    path("api/addresses/", include("apps.addresses.urls")),
    path("api/coupons/", include("apps.coupons.urls")),
    path("api/promotions/", include("apps.promotions.urls")),
    path("api/orders/", include("apps.orders.urls")),
    path(
        "api/reviews/",
        include(("apps.reviews.urls", "reviews"), namespace="reviews"),
    ),
    path("api/payments/", include("apps.payments.urls")),
    path("api/inventory/", include("apps.inventory.urls")),
    path("api/notifications/", include("apps.notifications.urls")),
    path("api/billing/", include("apps.billing.urls")),

    # =======================
    # ADMIN (before generic api/ so admin routes are never shadowed)
    # =======================
    path("api/admin/", include("apps.adminpanel_api.urls")),
    path("api/admin/", include("apps.shipping.urls_admin")),
    path("api/admin/", include("apps.ledger.urls_admin")),

    # Generic api/ matches last
    path("api/", include("apps.products.urls")),
    path("api/", include("apps.vendors.urls")),

    # =======================
    # SUPPORT
    # =======================
    path("api/support/", include("apps.support.urls")),


    # =======================
    # VENDOR (AUTHENTICATED)
    # =======================
    path("api/vendor/orders/", include("apps.orders.urls_vendor")),
    path("api/vendor/panel/", include("apps.vendor_panel.urls")),

    # =======================
    # LEDGER (VENDOR)
    # =======================
    path(
        "api/ledger/",
        include(("apps.ledger.urls", "ledger"), namespace="ledger"),
    ),

    # =======================
    # SHIPPING – PROVIDER
    # =======================
    path("api/shipping/", include("apps.shipping.urls")),

    # =======================
    # ANALYTICS (ADMIN)
    # =======================
    path(
        "api/analytics/",
        include(("apps.analytics.urls", "analytics"), namespace="analytics"),
    ),
    # =======================
    # PASSWORD RESET (Moved under /api/ for gateway routing)
    # =======================
    path(
        "api/password-reset/confirm/<uidb64>/<token>/",
        custom_password_reset_confirm,
        name="password_reset_confirm",
    ),
    path(
        "api/password-reset/complete/",
        auth_views.PasswordResetCompleteView.as_view(),
        name="password_reset_complete",
    ),
]


if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT,
    )
