from django.urls import path
from .views_vendor import VendorAnalyticsView

urlpatterns = [
    path("", VendorAnalyticsView.as_view(), name="vendor-analytics"),
]
