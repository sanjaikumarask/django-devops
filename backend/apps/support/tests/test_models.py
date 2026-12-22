import pytest
from apps.support.models import Ticket, TicketMessage


@pytest.mark.django_db
class TestSupportModels:

    def test_ticket_defaults(self, user):
        ticket = Ticket.objects.create(
            user=user,
            subject="Test",
        )
        assert ticket.status == "OPEN"
        assert ticket.priority == "MEDIUM"

    def test_ticket_str(self, ticket):
        assert f"#{ticket.id}" in str(ticket)

    def test_ticket_message_str(self, ticket_message):
        assert f"Ticket #{ticket_message.ticket_id}" in str(ticket_message)

    def test_ticket_message_cascade(self, ticket, user):
        TicketMessage.objects.create(
            ticket=ticket,
            sender=user,
            message="Another msg",
        )
        ticket.delete()
        assert TicketMessage.objects.count() == 0
