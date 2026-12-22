# apps/orders/services/order_status.py

def recompute_order_delivery_status(order):
    """
    Single source of truth for DELIVERY status.
    Uses valid Order.DELIVERY_STATUS_CHOICES values.
    """

    vendor_orders = order.vendor_orders.all()

    if not vendor_orders.exists():
        return

    statuses = set(vendor_orders.values_list("status", flat=True))

    if statuses == {"DELIVERED"}:
        order.delivery_status = "DELIVERED"
    elif "IN_TRANSIT" in statuses:
        order.delivery_status = "IN_TRANSIT"
    elif statuses & {"SHIPPED", "DELIVERED"}:
        order.delivery_status = "SHIPPED"
    elif statuses == {"CANCELLED"}:
        order.delivery_status = "CANCELLED"
    else:
        order.delivery_status = "NOT_SHIPPED"

    order.save(update_fields=["delivery_status"])
