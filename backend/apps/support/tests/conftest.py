import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.support.models import Ticket, TicketMessage
from apps.orders.models import Order

User = get_user_model()


@pytest.fixture
def client():
    return APIClient()


# --------------------
# USERS
# --------------------

@pytest.fixture
def user(db):
    return User.objects.create_user(
        username="user1",
        email="user1@test.com",
        password="pass1234",
    )


@pytest.fixture
def other_user(db):
    return User.objects.create_user(
        username="user2",
        email="user2@test.com",
        password="pass1234",
    )


@pytest.fixture
def admin_user(db):
    return User.objects.create_superuser(
        username="admin",
        email="admin@test.com",
        password="admin1234",
    )


@pytest.fixture
def staff_user(db):
    return User.objects.create_user(
        username="staff",
        email="staff@test.com",
        password="pass1234",
        is_staff=True,
    )


# --------------------
# ORDERS
# --------------------

@pytest.fixture
def order(db, user):
    return Order.objects.create(
        user=user,
        delivery_status="DELIVERED",
        total_amount=100,
    )


# --------------------
# TICKETS
# --------------------

@pytest.fixture
def ticket(db, user, order):
    return Ticket.objects.create(
        user=user,
        subject="Need help",
        priority="HIGH",
        order=order,
    )


@pytest.fixture
def ticket_message(db, ticket, user):
    return TicketMessage.objects.create(
        ticket=ticket,
        sender=user,
        message="Initial message",
    )
