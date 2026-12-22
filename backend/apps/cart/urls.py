from django.urls import path
from .views import (
    CartAddView, CartListView, CartClearView,
    CartUpdateView, CartRemoveView
)

app_name = "cart"

urlpatterns = [
    path("", CartListView.as_view(), name="list"),
    path("add/", CartAddView.as_view(), name="add"),
    path("update/", CartUpdateView.as_view(), name="update"),
    path("remove/", CartRemoveView.as_view(), name="remove"),
    path("clear/", CartClearView.as_view(), name="clear"),
]
