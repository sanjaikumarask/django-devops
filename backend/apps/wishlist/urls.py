from django.urls import path
from .views import WishlistViewSet

urlpatterns = [
    path('', WishlistViewSet.as_view({'get': 'list'}), name='wishlist-list'),
    path('add/', WishlistViewSet.as_view({'post': 'add_to_wishlist'}), name='wishlist-add'),
    path('remove/', WishlistViewSet.as_view({'delete': 'remove_from_wishlist'}), name='wishlist-remove'),
]
