import pytest
from rest_framework.test import APIRequestFactory

from apps.support.serializers import TicketCreateSerializer
from apps.support.models import Ticket, TicketMessage


@pytest.mark.django_db
class TestTicketCreateSerializer:

    def _get_serializer(self, user, data):
        factory = APIRequestFactory()
        request = factory.post("/")
        request.user = user
        return TicketCreateSerializer(
            data=data,
            context={"request": request},
        )

    def test_create_ticket_with_message(self, user):
        serializer = self._get_serializer(
            user,
            {
                "subject": "Help",
                "priority": "LOW",
                "message": "I need help",
            },
        )

        assert serializer.is_valid(), serializer.errors
        ticket = serializer.save()

        assert Ticket.objects.count() == 1
        assert TicketMessage.objects.count() == 1
        assert ticket.messages.first().message == "I need help"

    def test_invalid_order_rejected(self, user):
        serializer = self._get_serializer(
            user,
            {
                "subject": "Help",
                "priority": "LOW",
                "message": "Test",
                "order_id": 999,
            },
        )

        assert not serializer.is_valid()
        assert "order_id" in serializer.errors
