# apps/common/views.py
import socket
from django.http import JsonResponse

def health(request):
    return JsonResponse({
        "status": "ok",
        "host": socket.gethostname()
    })
