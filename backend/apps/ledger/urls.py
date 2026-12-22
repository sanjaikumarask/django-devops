# apps/ledger/urls.py
from django.urls import path
from .views import VendorEarningsAPI

app_name = "ledger"  # ✅ REQUIRED if namespaced

urlpatterns = [
    path(
        "vendor/earnings/",
        VendorEarningsAPI.as_view(),
        name="vendor-earnings",
    ),
]
