import { useEffect, useState } from "react";
import {
  getVendorOrders,
  updateVendorOrderStatus,
} from "../services/vendorApi";

import { STATUS_FLOW, STATUS_LABELS } from "../utils/orderStatus";

export default function VendorOrders() {
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [updatingId, setUpdatingId] = useState(null);

  async function loadOrders() {
    setLoading(true);
    setError("");

    try {
      const data = await getVendorOrders();
      const list = Array.isArray(data)
        ? data
        : data?.orders || data?.results || [];
      setOrders(list);
    } catch (err) {
      console.error("Load vendor orders failed:", err);
      setError("Failed to load orders");
    } finally {
      setLoading(false);
    }
  }

  async function changeStatus(orderId, nextStatus) {
    // 🔒 HARD RULES — DO NOT TRUST UI ALONE
    if (
      nextStatus === "SHIPPED" ||
      nextStatus === "DELIVERED"
    ) {
      alert("Shipping is handled by admin");
      return;
    }

    setUpdatingId(orderId);

    try {
      await updateVendorOrderStatus(orderId, nextStatus);

      // Reload orders to reflect authoritative backend state
      await loadOrders();
    } catch (err) {
      console.error(
        "Status update failed:",
        err?.response?.data || err
      );
      alert("Status update failed");
    } finally {
      setUpdatingId(null);
    }
  }

  useEffect(() => {
    loadOrders();
  }, []);

  if (loading) return <p>Loading orders…</p>;
  if (error) return <p style={{ color: "red" }}>{error}</p>;

  return (
    <div>
      <h2>Vendor Orders</h2>

      {orders.length === 0 && <p>No orders yet.</p>}

      {orders.map((order) => {
        const nextStatuses = STATUS_FLOW[order.status] || [];

        const isDelivered = order.status === "DELIVERED";
        const isCancelled = order.status === "CANCELLED";
        const isReadyToShip = order.status === "READY_TO_SHIP";

        const isLocked =
          isDelivered || isCancelled || isReadyToShip;

        return (
          <div
            key={order.id}
            style={{
              border: "1px solid #ccc",
              padding: 16,
              marginBottom: 12,
              borderRadius: 6,
              opacity: isLocked ? 0.85 : 1,
            }}
          >
            <p>
              <b>Order ID:</b>{" "}
              {order.order_number ||
                order.order_id ||
                order.id}
            </p>

            <p>
              <b>Status:</b>{" "}
              {STATUS_LABELS[order.status] || order.status}
            </p>

            {order.subtotal !== undefined && (
              <p><b>Subtotal:</b> ₹{order.subtotal}</p>
            )}
            {order.commission !== undefined && (
              <p><b>Commission:</b> ₹{order.commission}</p>
            )}
            <p><b>Earning:</b> ₹{order.vendor_earning ?? 0}</p>

            {order.items?.length > 0 && (
              <>
                <b>Items:</b>
                <ul>
                  {order.items.map((item) => (
                    <li key={item.id || item.sku}>
                      {item.name || item.product_name} × {item.qty ?? item.quantity}
                    </li>
                  ))}
                </ul>
              </>
            )}

            {isDelivered && (
              <p style={{ color: "green" }}>
                ✅ Order delivered (locked)
              </p>
            )}

            {isCancelled && (
              <p style={{ color: "red" }}>
                ❌ Order cancelled
              </p>
            )}

            {isReadyToShip && (
              <p style={{ color: "#0a58ca" }}>
                📦 Ready to ship (admin will handle shipping)
              </p>
            )}

            {!isLocked &&
              nextStatuses.map((next) => (
                <button
                  key={next}
                  onClick={() =>
                    changeStatus(order.id, next)
                  }
                  disabled={updatingId === order.id}
                  style={{ marginRight: 8 }}
                >
                  {updatingId === order.id
                    ? "Updating..."
                    : STATUS_LABELS[next] || next}
                </button>
              ))}
          </div>
        );
      })}
    </div>
  );
}
