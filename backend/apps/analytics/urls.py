from django.urls import path
from .views.system import SystemHealthAPI
from .views.categories import CategorySalesAPI, CategoryDistributionAPI
from .views.customers import CustomerSegmentsAPI
from .views.products import TopProductsAPI
from .views.sales import SalesSummaryAPI

urlpatterns = [
    path("customers/segments/", CustomerSegmentsAPI.as_view(), name="analytics-customer-segments"),
    path("products/top/", TopProductsAPI.as_view(), name="analytics-top-products"),
    path("categories/sales/", CategorySalesAPI.as_view(), name="analytics-category-sales"),
    path("categories/distribution/", CategoryDistributionAPI.as_view(), name="analytics-category-dist"),
    path("sales-summary/", SalesSummaryAPI.as_view(), name="analytics-sales-summary"),
    path("system/health/", SystemHealthAPI.as_view(), name="analytics-system-health"),
]
