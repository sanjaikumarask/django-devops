# apps/common/tests/test_views.py

import json
from django.test import RequestFactory
from apps.common.views import health


def test_health_view():
    rf = RequestFactory()
    request = rf.get("/health/")

    response = health(request)

    assert response.status_code == 200

    data = json.loads(response.content.decode())

    assert data["status"] == "ok"
    assert "host" in data
