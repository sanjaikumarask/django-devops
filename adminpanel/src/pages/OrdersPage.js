import React, { useEffect, useState, useCallback } from "react";
import {
  fetchOrders,
  fetchOrder,
  createShipment,
  shipShipment, // ✅ ADDED
} from "../api/orders";
import "../styles.css";

/* =======================
   Shipment Timeline
======================= */
function ShipmentTimeline({ events }) {
  if (!Array.isArray(events) || events.length === 0) {
    return <p style={{ color: "#777" }}>No tracking events yet.</p>;
  }

  return (
    <div style={{ marginTop: 10 }}>
      {events.map((e, i) => (
        <div key={i} style={{ marginBottom: 8 }}>
          <strong>{e.event_code}</strong>
          <div style={{ fontSize: 12, color: "#777" }}>
            {new Date(e.event_time).toLocaleString()}
          </div>
          {e.event_message && <div>{e.event_message}</div>}
        </div>
      ))}
    </div>
  );
}

export default function OrdersPage() {
  const [orders, setOrders] = useState([]);
  const [selectedOrderId, setSelectedOrderId] = useState(null);
  const [selectedOrder, setSelectedOrder] = useState(null);
  const [loading, setLoading] = useState(true);
  const [detailLoading, setDetailLoading] = useState(false);
  const [shippingId, setShippingId] = useState(null);

  const loadOrders = useCallback(async () => {
    setLoading(true);
    try {
      const res = await fetchOrders();
      setOrders(Array.isArray(res) ? res : res?.results || []);
    } catch (err) {
      console.error("Failed to load orders", err);
      setOrders([]);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadOrders();
  }, [loadOrders]);

  const selectOrder = async (orderId) => {
    setSelectedOrderId(orderId);
    setDetailLoading(true);
    setSelectedOrder(null);

    try {
      const data = await fetchOrder(orderId);
      setSelectedOrder(data);
    } catch (err) {
      console.error("Failed to load order detail", err);
    } finally {
      setDetailLoading(false);
    }
  };

  /* =======================
     CREATE SHIPMENT
  ======================= */
  const handleCreateShipment = async (vendorOrder) => {
    if (vendorOrder.status !== "PACKED") {
      alert("Vendor order must be PACKED");
      return;
    }

    if (!window.confirm("Create shipment & send to Shiprocket?")) return;

    try {
      setShippingId(vendorOrder.id);

      await createShipment(vendorOrder.id);

      const refreshed = await fetchOrder(selectedOrder.id);
      setSelectedOrder(refreshed);
    } catch (err) {
      console.error("Create shipment failed", err);
      alert("Shipment creation failed. Check backend logs.");
    } finally {
      setShippingId(null);
    }
  };

  /* =======================
     🚚 SHIP SHIPMENT (REAL)
  ======================= */
  const handleShipShipment = async (shipment) => {
    if (!window.confirm("Ship this order via Shiprocket?")) return;

    try {
      setShippingId(shipment.id);

      await shipShipment(shipment.id);

      const refreshed = await fetchOrder(selectedOrder.id);
      setSelectedOrder(refreshed);
    } catch (err) {
      console.error("Ship failed", err);
      alert(
        err?.response?.data?.error ||
        "Shipping failed. Check wallet / logs."
      );
    } finally {
      setShippingId(null);
    }
  };

  return (
    <div className="page">
      <h2>Orders</h2>

      {loading ? (
        <p>Loading…</p>
      ) : (
        <table className="table">
          <thead>
            <tr>
              <th>ID</th>
              <th>Total</th>
              <th>Status</th>
              <th>Payment</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            {orders.map((o) => (
              <tr key={o.id}>
                <td>{o.id}</td>
                <td>{o.total_amount}</td>
                <td>{o.order_status}</td>
                <td>{o.payment_status}</td>
                <td>
                  <button onClick={() => selectOrder(o.id)}>
                    View
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}

      {selectedOrder && !detailLoading && (
        <div style={{ marginTop: 24 }}>
          <h3>Order #{selectedOrder.id}</h3>

          <h4>Vendor Orders</h4>

          {(selectedOrder.vendor_orders || []).map((vo) => (
            <div
              key={vo.id}
              style={{
                border: "1px solid #ddd",
                padding: 12,
                marginBottom: 12,
              }}
            >
              <p><strong>Status:</strong> {vo.status}</p>

              {/* CREATE */}
              {vo.status === "PACKED" && !vo.shipment && (
                <button
                  disabled={shippingId === vo.id}
                  onClick={() => handleCreateShipment(vo)}
                >
                  {shippingId === vo.id
                    ? "Creating shipment…"
                    : "🚚 Create Shipment"}
                </button>
              )}

              {/* SHIP */}
              {vo.shipment && (
                <>
                  <p><strong>Shipment:</strong> {vo.shipment.status}</p>
                  <p><strong>AWB:</strong> {vo.shipment.awb_code || "-"}</p>

                  {vo.shipment.status === "REQUESTED" && (
                    <button
                      disabled={shippingId === vo.shipment.id}
                      onClick={() => handleShipShipment(vo.shipment)}
                    >
                      {shippingId === vo.shipment.id
                        ? "Shipping…"
                        : "📦 Ship Order"}
                    </button>
                  )}

                  <ShipmentTimeline events={vo.shipment.events} />
                </>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
