from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views_public import PublicProductViewSet
from .views_admin import AdminProductViewSet, AdminCategoryViewSet, PublicCategoryViewSet

public_router = DefaultRouter()
public_router.register("products", PublicProductViewSet, basename="products")
public_router.register("categories", PublicCategoryViewSet, basename="categories")

admin_router = DefaultRouter()
admin_router.register("products", AdminProductViewSet, basename="admin-products")
admin_router.register("categories", AdminCategoryViewSet, basename="admin-categories")

urlpatterns = [
    path("", include(public_router.urls)),
    path("admin/", include(admin_router.urls)),
]
