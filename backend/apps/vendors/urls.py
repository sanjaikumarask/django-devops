from django.urls import path
from .api import VendorSignupView, VendorMeView

urlpatterns = [
    path("vendors/signup/", VendorSignupView.as_view(), name="vendor-signup"),
    path("vendors/me/", VendorMeView.as_view(), name="vendor-me"),
]
