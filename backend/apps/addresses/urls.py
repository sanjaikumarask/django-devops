from django.urls import path
from .views import AddressViewSet

urlpatterns = [
    path('', AddressViewSet.as_view({'get': 'list', 'post': 'create'}), name='address-list'),
    path('<int:pk>/', AddressViewSet.as_view({'get': 'retrieve', 'put': 'update', 'patch': 'partial_update', 'delete': 'destroy'}), name='address-detail'),
    path('<int:pk>/set-default/', AddressViewSet.as_view({'post': 'set_default'}), name='address-set-default'),
]
