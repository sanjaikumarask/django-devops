from decimal import Decimal
from apps.orders.models import Order, VendorOrder, OrderItem
from apps.vendors.models import Vendor


def create_order(**kwargs):
    data = {
        "total_amount": Decimal("100.00"),
        "customer_info": {"name": "Test User"},
    }
    data.update(kwargs)
    return Order.objects.create(**data)


def create_vendor(db):
    return Vendor.objects.create(name="Test Vendor")


def create_vendor_order(order, vendor, **kwargs):
    data = {
        "subtotal": Decimal("80.00"),
        "commission": Decimal("20.00"),
        "vendor_earning": Decimal("60.00"),
    }
    data.update(kwargs)
    return VendorOrder.objects.create(
        order=order,
        vendor=vendor,
        **data
    )


def create_order_item(order, **kwargs):
    data = {
        "sku": "SKU-001",
        "name": "Test Product",
        "price": Decimal("50.00"),
        "qty": 2,
    }
    data.update(kwargs)
    return OrderItem.objects.create(order=order, **data)
