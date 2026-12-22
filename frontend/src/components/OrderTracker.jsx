// src/components/OrderTracker.jsx
import React from "react";

export default function OrderTracker({ order }) {
  if (!order) return null;

  const shipment = order.shipment;
  const events = shipment?.events || [];

  return (
    <div style={{ maxWidth: 700, margin: "0 auto" }}>
      <h2>Order #{order.id}</h2>
      <p>
        <strong>Status:</strong> {order.order_status} |{" "}
        <strong>Payment:</strong> {order.payment_status}
      </p>

      <h3>📦 Shipment</h3>

      {shipment ? (
        <>
          <p><strong>Status:</strong> {shipment.status}</p>
          <p><strong>AWB:</strong> {shipment.awb_code || "-"}</p>
          <p><strong>Courier:</strong> {shipment.courier_name || "-"}</p>

          {shipment.tracking_url && (
            <p>
              <a href={shipment.tracking_url} target="_blank" rel="noreferrer">
                🔗 Open Courier Tracking
              </a>
            </p>
          )}

          <h4 style={{ marginTop: 16 }}>🕒 Tracking Timeline</h4>

          {events.length ? (
            <div style={{ marginTop: 10 }}>
              {events.map((e, i) => (
                <div key={i} style={{ display: "flex", marginBottom: 14 }}>
                  <div style={{ width: 20 }}>
                    <div
                      style={{
                        width: 10,
                        height: 10,
                        borderRadius: "50%",
                        background: "#4f46e5",
                        margin: "0 auto",
                      }}
                    />
                    {i !== events.length - 1 && (
                      <div
                        style={{
                          width: 2,
                          minHeight: 30,
                          background: "#4f46e5",
                          margin: "0 auto",
                        }}
                      />
                    )}
                  </div>
                  <div style={{ marginLeft: 10 }}>
                    <strong>{e.event_message}</strong>
                    <div style={{ fontSize: 12, color: "#888" }}>
                      {new Date(e.event_time).toLocaleString()}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p>No tracking events yet.</p>
          )}
        </>
      ) : (
        <p>No shipment created yet.</p>
      )}
    </div>
  );
}
