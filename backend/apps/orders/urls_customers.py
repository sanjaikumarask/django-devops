# apps/orders/urls_customers.py

from django.urls import path
from .api_customers import CustomerOrdersAPI

urlpatterns = [
    path("<int:customer_id>/", CustomerOrdersAPI.as_view()),
]
