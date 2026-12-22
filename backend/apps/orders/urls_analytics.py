from django.urls import path
from .api_analytics import AdminMetricsView

urlpatterns = [
    path("metrics/", AdminMetricsView.as_view(), name="metrics"),
]
