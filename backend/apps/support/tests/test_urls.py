import pytest
from django.urls import resolve, reverse
from apps.support.views import TicketViewSet, AdminTicketViewSet


@pytest.mark.parametrize(
    "name, viewset",
    [
        ("support-tickets-list", TicketViewSet),
        ("admin-support-tickets-list", AdminTicketViewSet),
    ],
)
def test_support_routes(name, viewset):
    url = reverse(name)
    match = resolve(url)
    assert match.func.cls == viewset
