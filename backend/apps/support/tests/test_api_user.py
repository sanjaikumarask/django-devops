import pytest
from django.urls import reverse
from rest_framework import status

from apps.support.models import Ticket, TicketMessage


@pytest.mark.django_db
class TestUserTicketAPI:

    def test_create_ticket(self, client, user):
        client.force_authenticate(user)

        url = reverse("support-tickets-list")
        response = client.post(
            url,
            {
                "subject": "Login issue",
                "priority": "HIGH",
                "message": "Can't login",
            },
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED
        assert Ticket.objects.count() == 1
        assert TicketMessage.objects.count() == 1

    def test_user_sees_only_own_tickets(self, client, user, other_user, ticket):
        Ticket.objects.create(
            user=other_user,
            subject="Other",
        )

        client.force_authenticate(user)
        url = reverse("support-tickets-list")
        response = client.get(url)

        assert response.status_code == 200
        assert len(response.data) == 1

    def test_user_reply(self, client, user, ticket):
        client.force_authenticate(user)

        url = reverse(
            "support-tickets-reply",
            kwargs={"pk": ticket.id},
        )

        response = client.post(
            url,
            {"message": "More info"},
        )

        assert response.status_code == 201
        assert TicketMessage.objects.count() == 1

    def test_user_cannot_reply_closed_ticket(self, client, user, ticket):
        ticket.status = "CLOSED"
        ticket.save()

        client.force_authenticate(user)
        url = reverse(
            "support-tickets-reply",
            kwargs={"pk": ticket.id},
        )

        response = client.post(url, {"message": "Test"})
        assert response.status_code == 400

    def test_user_close_ticket(self, client, user, ticket):
        ticket.status = "RESOLVED"
        ticket.save()

        client.force_authenticate(user)
        url = reverse(
            "support-tickets-close",
            kwargs={"pk": ticket.id},
        )

        response = client.patch(url)
        assert response.status_code == 200
        ticket.refresh_from_db()
        assert ticket.status == "CLOSED"
