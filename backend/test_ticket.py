
import os
import django
from django.conf import settings

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.contrib.auth import get_user_model
from apps.support.serializers import TicketCreateSerializer
from rest_framework.request import Request
from rest_framework.test import APIRequestFactory

User = get_user_model()
user = User.objects.get(username='sanjairohit264@gmail.com')

factory = APIRequestFactory()
request = factory.post('/api/support/tickets/', {
    'subject': 'Test Subject',
    'description': 'Test Description',
    'category': 'OTHERS',
    'priority': 'MEDIUM'
}, format='json')

# DRF Request wrapper
from rest_framework.request import Request
drf_request = Request(request)
drf_request.user = user

serializer = TicketCreateSerializer(data=drf_request.data, context={'request': drf_request})
if serializer.is_valid():
    ticket = serializer.save()
    print(f"SUCCESS: Created ticket {ticket.id}")
else:
    print(f"ERROR: {serializer.errors}")
