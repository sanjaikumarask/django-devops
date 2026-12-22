from decimal import Decimal
from django.contrib.auth import get_user_model
from apps.vendors.models import Vendor
from apps.products.models import Product

User = get_user_model()

def create_vendor(name="Test Vendor"):
    user = User.objects.create_user(
        username=f"{name.lower().replace(' ', '_')}_owner",
        email=f"{name.lower().replace(' ', '_')}@test.com",
        password="123",
    )
    return Vendor.objects.create(
        owner=user,
        name=name,
        is_active=True,
        is_approved=True,
    )

def create_product(
    *,
    vendor=None,
    sku="SKU-TEST",
    name="Test Product",
    price=Decimal("100.00"),
):
    if vendor is None:
        vendor = create_vendor()

    return Product.objects.create(
        vendor=vendor,
        sku=sku,
        name=name,
        price=price,
    )
