import pytest
from decimal import Decimal
from django.urls import reverse
from django.contrib.auth import get_user_model

from apps.orders.models import Order

User = get_user_model()

# ======================================================
# FIXTURES
# ======================================================

@pytest.fixture
def customer_user(db):
    return User.objects.create_user(
        username="customer",
        email="customer@example.com",
        password="pass1234",
        is_staff=False,
    )


@pytest.fixture
def paid_order(db, customer_user):
    return Order.objects.create(
        user=customer_user,
        total_amount=Decimal("500.00"),
        payment_status=Order.PAYMENT_PAID,
        order_status=Order.STATUS_CONFIRMED,
    )


# ======================================================
# TESTS
# ======================================================

@pytest.mark.django_db
def test_admin_order_detail_not_found(auth_admin_client):
    url = reverse(
        "adminpanel:admin-order-detail",  # ✅ FIXED
        args=[99999],
    )

    res = auth_admin_client.get(url)
    assert res.status_code == 404


@pytest.mark.django_db
def test_admin_order_detail_non_admin_forbidden(
    client,
    customer_user,
    paid_order,
):
    client.force_authenticate(customer_user)

    url = reverse(
        "adminpanel:admin-order-detail",  # ✅ FIXED
        args=[paid_order.id],
    )

    res = client.get(url)
    assert res.status_code == 403
