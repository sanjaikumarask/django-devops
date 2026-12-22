# apps/payments/urls.py

from django.urls import path
from .views import create_payment_order, VerifyPaymentAPI
from .webhooks import razorpay_webhook

urlpatterns = [
    # Frontend → create Razorpay order
    path("create-order/", create_payment_order, name="payment-create-order"),
    path("initiate/", create_payment_order, name="payment-initiate"),

    # Frontend → optional immediate verification (NOT source of truth)
    path("verify/", VerifyPaymentAPI.as_view(), name="payment-verify"),

    # Razorpay → webhook (SOURCE OF TRUTH)
    path("webhook/", razorpay_webhook, name="razorpay-webhook"),
]
