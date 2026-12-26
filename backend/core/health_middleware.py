from django.http import JsonResponse


class HealthCheckMiddleware:
    """Answer the load balancer health check before ALLOWED_HOSTS validation."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path == "/api/health/":
            return JsonResponse({"status": "ok"})
        return self.get_response(request)
