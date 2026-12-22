import pytest
from django.urls import reverse
from rest_framework import status


@pytest.mark.django_db
class TestAdminTicketAPI:

    def test_admin_list_tickets(self, client, admin_user, ticket):
        client.force_authenticate(admin_user)

        url = reverse("admin-support-tickets-list")
        response = client.get(url)

        assert response.status_code == 200
        assert len(response.data) == 1

    def test_admin_assign_ticket(
        self, client, admin_user, staff_user, ticket
    ):
        client.force_authenticate(admin_user)

        url = reverse(
            "admin-support-tickets-assign",
            kwargs={"pk": ticket.id},
        )

        response = client.patch(
            url,
            {"user_id": staff_user.id},
        )

        assert response.status_code == 200
        ticket.refresh_from_db()
        assert ticket.assigned_to == staff_user
        assert ticket.status == "IN_PROGRESS"

    def test_admin_invalid_status_transition(
        self, client, admin_user, ticket
    ):
        client.force_authenticate(admin_user)

        url = reverse(
            "admin-support-tickets-update-status",
            kwargs={"pk": ticket.id},
        )

        response = client.patch(
            url,
            {"status": "CLOSED"},
        )

        assert response.status_code == 400
