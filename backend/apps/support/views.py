from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser

from .models import Ticket, TicketMessage, FAQ, ContactMessage
from .serializers import (
    TicketSerializer,
    TicketListSerializer,
    TicketCreateSerializer,
    TicketMessageSerializer,
    FAQSerializer,
    ContactMessageSerializer,
)

VALID_TRANSITIONS = {
    "OPEN": ["IN_PROGRESS", "WAITING"],
    "IN_PROGRESS": ["WAITING", "RESOLVED"],
    "WAITING": ["IN_PROGRESS", "RESOLVED"],
    "RESOLVED": ["CLOSED"],
    "CLOSED": [],
}


# ===========================
# USER TICKETS
# ===========================
class TicketViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_queryset(self):
        return Ticket.objects.filter(
            user=self.request.user
        ).order_by("-updated_at")

    def get_serializer_class(self):
        if self.action == "list":
            return TicketListSerializer
        if self.action == "create":
            return TicketCreateSerializer
        return TicketSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ticket = serializer.save()

        try:
            from apps.common.realtime import push_admin_notification
            push_admin_notification({
                "type": "ticket.created", 
                "ticket_id": ticket.id, 
                "subject": ticket.subject
            })
        except Exception as e:
            import logging
            logging.error(f"Failed to push WS admin ticket notify: {e}")

        out = TicketSerializer(ticket, context={"request": request})
        return Response(out.data, status=status.HTTP_201_CREATED)

    def destroy(self, request, *args, **kwargs):
        return Response(
            {"detail": "Deleting tickets is not allowed"},
            status=status.HTTP_405_METHOD_NOT_ALLOWED,
        )

    @action(detail=True, methods=["patch"])
    def close(self, request, pk=None):
        ticket = self.get_object()

        if ticket.status != "RESOLVED":
            return Response(
                {"detail": "Only resolved tickets can be closed"},
                status=400,
            )

        ticket.status = "CLOSED"
        ticket.save(update_fields=["status"])
        return Response({"status": ticket.status})

    # 🔁 User reply
    @action(detail=True, methods=["post"])
    def reply(self, request, pk=None):
        ticket = self.get_object()

        if ticket.status == "CLOSED":
            return Response({"detail": "Ticket is closed"}, status=400)

        msg = request.data.get("message")
        attachment = request.FILES.get("attachment")

        if not msg:
            return Response({"detail": "message required"}, status=400)

        reply = TicketMessage.objects.create(
            ticket=ticket,
            sender=request.user,
            message=msg,
            attachment=attachment,
        )

        # Notify Admin Real-time
        try:
            from apps.common.realtime import push_admin_notification
            push_admin_notification({
                "type": "ticket.reply",
                "ticket_id": ticket.id,
                "subject": ticket.subject,
                "message": msg[:100]
            })
        except Exception as e:
            import logging
            logging.error(f"Failed to push WS admin ticket reply notify: {e}")

        # If it was WAITING (for user), move it back to OPEN or IN_PROGRESS?
        # Typically move back to OPEN to signal admin intervention is needed
        if ticket.status == "WAITING":
            ticket.status = "OPEN"
            ticket.save(update_fields=["status"])

        return Response(
            TicketMessageSerializer(reply).data,
            status=status.HTTP_201_CREATED,
        )


# ===========================
# ADMIN MANAGEMENT
# ===========================
class AdminTicketViewSet(viewsets.ModelViewSet):
    queryset = Ticket.objects.all().order_by("-updated_at")
    permission_classes = [permissions.IsAdminUser]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_serializer_class(self):
        if self.action == "list":
            return TicketListSerializer
        return TicketSerializer

    def destroy(self, request, *args, **kwargs):
        return Response(
            {"detail": "Deleting tickets is not allowed"},
            status=status.HTTP_405_METHOD_NOT_ALLOWED,
        )

    @action(detail=True, methods=["post"])
    def reply(self, request, pk=None):
        ticket = self.get_object()

        if ticket.status == "CLOSED":
            return Response({"detail": "Ticket is closed"}, status=400)

        msg = request.data.get("message")
        attachment = request.FILES.get("attachment")

        if not msg:
            return Response({"detail": "message required"}, status=400)

        reply = TicketMessage.objects.create(
            ticket=ticket,
            sender=request.user,
            message=msg,
            attachment=attachment,
        )

        # ✅ Notify User
        try:
            from apps.notifications.models import Notification
            from apps.common.realtime import push_user_notification

            # Persistence
            Notification.objects.create(
                user=ticket.user,
                title=f"Support Update: Ticket #{ticket.id}",
                message=msg[:100] + ("..." if len(msg) > 100 else ""),
                notification_type="SUPPORT"
            )

            # Real-time WebSocket
            push_user_notification(ticket.user.id, {
                "type": "ticket.reply",
                "ticket_id": ticket.id,
                "message": msg[:200]
            })
        except Exception as e:
            import logging
            logging.error(f"Failed to create user notify for ticket reply: {e}")

        if ticket.status in ["OPEN", "IN_PROGRESS"]:
            ticket.status = "WAITING"
            ticket.save(update_fields=["status"])

        return Response(
            TicketMessageSerializer(reply).data,
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=["patch"])
    def update_status(self, request, pk=None):
        ticket = self.get_object()
        new_status = request.data.get("status")

        allowed = VALID_TRANSITIONS.get(ticket.status, [])
        if new_status not in allowed:
            return Response(
                {
                    "detail": f"Invalid transition from {ticket.status} → {new_status}",
                    "allowed": allowed,
                },
                status=400,
            )

        ticket.status = new_status
        ticket.save(update_fields=["status"])
        return Response({"status": ticket.status})

    @action(detail=True, methods=["patch"])
    def assign(self, request, pk=None):
        from django.contrib.auth import get_user_model

        User = get_user_model()
        ticket = self.get_object()
        user_id = request.data.get("user_id")

        if not user_id:
            return Response({"detail": "user_id required"}, status=400)

        try:
            agent = User.objects.get(id=user_id, is_staff=True)
        except User.DoesNotExist:
            return Response({"detail": "Invalid staff user"}, status=400)

        ticket.assigned_to = agent
        if ticket.status == "OPEN":
            ticket.status = "IN_PROGRESS"

        ticket.save(update_fields=["assigned_to", "status"])
        return Response(
            {"assigned_to": agent.id, "status": ticket.status}
        )


class FAQViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = FAQ.objects.filter(is_active=True)
    serializer_class = FAQSerializer
    permission_classes = [permissions.AllowAny]


class ContactMessageViewSet(viewsets.ModelViewSet):
    queryset = ContactMessage.objects.all()
    serializer_class = ContactMessageSerializer
    permission_classes = [permissions.AllowAny]

    def get_permissions(self):
        if self.action == "create":
            return [permissions.AllowAny()]
        return [permissions.IsAdminUser()]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        msg = serializer.save()

        try:
            from apps.common.realtime import push_admin_notification
            push_admin_notification({
                "type": "contact.created", 
                "contact_id": msg.id, 
                "subject": msg.subject
            })
        except Exception as e:
            import logging
            logging.error(f"Failed to push WS admin contact notify: {e}")

        return Response(serializer.data, status=status.HTTP_201_CREATED)
