from rest_framework import serializers
from .models import Ticket, TicketMessage, FAQ, ContactMessage
from apps.orders.models import Order


class TicketMessageSerializer(serializers.ModelSerializer):
    sender = serializers.CharField(source="sender.username", read_only=True)

    class Meta:
        model = TicketMessage
        fields = ["id", "sender", "message", "attachment", "created_at"]


class TicketSerializer(serializers.ModelSerializer):
    messages = TicketMessageSerializer(many=True, read_only=True)
    user_name = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = Ticket
        fields = [
            "id",
            "subject",
            "category",
            "status",
            "priority",
            "user_name",
            "order",
            "assigned_to",
            "created_at",
            "attachment",
            "messages",
        ]
        read_only_fields = ["status", "assigned_to"]


class TicketListSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source="user.username", read_only=True)
    messages_count = serializers.IntegerField(source="messages.count", read_only=True)

    class Meta:
        model = Ticket
        fields = [
            "id",
            "subject",
            "category",
            "status",
            "priority",
            "user_name",
            "created_at",
            "messages_count",
        ]


# ✅ INPUT serializer only
class TicketCreateSerializer(serializers.Serializer):
    subject = serializers.CharField(max_length=255)
    category = serializers.CharField(required=False, default="OTHER")
    priority = serializers.CharField(required=False, default="MEDIUM")
    message = serializers.CharField(required=False, write_only=True)
    description = serializers.CharField(required=False, write_only=True)  # Mobile app compatibility
    order_id = serializers.IntegerField(required=False, write_only=True, allow_null=True)
    attachment = serializers.FileField(required=False, allow_null=True)

    def validate(self, attrs):
        request = self.context["request"]
        user = request.user
        order_id = attrs.get("order_id")

        # Handle category mapping (Mobile app uses 'OTHERS')
        cat = attrs.get("category", "OTHER").upper()
        if cat == "OTHERS":
            cat = "OTHER"
        
        # Validate category if it exists in choices
        valid_cats = [c[0] for c in Ticket.CATEGORY_CHOICES]
        if cat not in valid_cats:
            cat = "OTHER"
        attrs["category"] = cat

        # Handle message/description alias
        msg = attrs.get("message") or attrs.get("description")
        if not msg:
            raise serializers.ValidationError(
                {"detail": "Description or message is required"}
            )
        attrs["message"] = msg

        if order_id:
            if not Order.objects.filter(id=order_id, user=user).exists():
                raise serializers.ValidationError(
                    {"order_id": "Invalid order for this user"}
                )

        return attrs

    def create(self, validated_data):
        request = self.context["request"]
        user = request.user

        msg = validated_data.pop("message")
        # remove description if it exists to avoid type error in models
        validated_data.pop("description", None)
        order_id = validated_data.pop("order_id", None)
        attachment = validated_data.pop("attachment", None)

        order = None
        if order_id:
            order = Order.objects.filter(id=order_id, user=user).first()

        ticket = Ticket.objects.create(
            user=user,
            order=order,
            attachment=attachment,
            **validated_data,
        )

        TicketMessage.objects.create(
            ticket=ticket,
            sender=user,
            message=msg,
        )

        return ticket


class FAQSerializer(serializers.ModelSerializer):
    class Meta:
        model = FAQ
        fields = ["id", "question", "answer"]


class ContactMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactMessage
        fields = ["id", "name", "email", "subject", "message", "created_at"]
        read_only_fields = ["id", "created_at"]
