from rest_framework import generics, permissions, status
from rest_framework.response import Response
from .serializers import UserProfileSerializer, UserProfileUpdateSerializer, UserSerializer
from .models import UserProfile

class UserProfileView(generics.RetrieveUpdateAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        profile, created = UserProfile.objects.get_or_create(user=self.request.user)
        return profile

    def get_serializer_class(self):
        if self.request.method in ["PATCH", "PUT"]:
            return UserProfileUpdateSerializer
        return UserSerializer

    def retrieve(self, request, *args, **kwargs):
        # We want to return the full user data (with profile) for GET
        user = request.user
        serializer = UserSerializer(user)
        return Response(serializer.data)

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        
        from apps.notifications.utils import send_notification_event
        send_notification_event("profile.updated", {
            "user_id": request.user.id
        })

        # Return the updated user data
        return Response(UserSerializer(request.user).data)
