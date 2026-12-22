# apps/support/urls.py
from rest_framework.routers import DefaultRouter
from .views import TicketViewSet, AdminTicketViewSet, FAQViewSet, ContactMessageViewSet

router = DefaultRouter()
router.register(r"tickets", TicketViewSet, basename="support-tickets")
router.register(r"admin/tickets", AdminTicketViewSet, basename="admin-support-tickets")
router.register(r"faqs", FAQViewSet, basename="support-faqs")
router.register(r"contact", ContactMessageViewSet, basename="support-contact")

urlpatterns = router.urls
