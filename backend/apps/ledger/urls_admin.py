from django.urls import path

from apps.ledger.api_admin import AdminSettleVendorPayoutAPI
from apps.ledger.api_admin_fail import AdminFailVendorPayoutAPI
from apps.ledger.api_admin_retry import AdminRetryVendorPayoutAPI
from apps.ledger.api_admin_list import (
    AdminPendingPayoutsAPI,
    AdminSettledPayoutsAPI,
)

urlpatterns = [
    # ==============================
    # 💰 ADMIN PAYOUT ACTIONS
    # ==============================

    # POST /api/admin/ledger/<ledger_id>/settle/
    path(
        "ledger/<int:ledger_id>/settle/",
        AdminSettleVendorPayoutAPI.as_view(),
        name="admin-ledger-settle",
    ),

    # POST /api/admin/ledger/<ledger_id>/fail/
    path(
        "ledger/<int:ledger_id>/fail/",
        AdminFailVendorPayoutAPI.as_view(),
        name="admin-ledger-fail",
    ),

    # POST /api/admin/ledger/<ledger_id>/retry/
    path(
        "ledger/<int:ledger_id>/retry/",
        AdminRetryVendorPayoutAPI.as_view(),
        name="admin-ledger-retry",
    ),

    # ==============================
    # 📋 ADMIN PAYOUT LISTS
    # ==============================

    # GET /api/admin/ledger/pending/
    path(
        "ledger/pending/",
        AdminPendingPayoutsAPI.as_view(),
        name="admin-ledger-pending",
    ),

    # GET /api/admin/ledger/settled/
    path(
        "ledger/settled/",
        AdminSettledPayoutsAPI.as_view(),
        name="admin-ledger-settled",
    ),
]
