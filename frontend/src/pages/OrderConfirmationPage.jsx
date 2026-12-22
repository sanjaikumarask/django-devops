import React, { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import api from "../services/api";
import OrderTracker from "../components/OrderTracker";
import "../styles/OrderConfirmationPage.css";

export default function OrderConfirmationPage() {
  const { orderId } = useParams();
  const navigate = useNavigate();

  const [order, setOrder] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!orderId) {
      setError("Invalid order link.");
      setLoading(false);
      return;
    }

    const fetchOrder = async () => {
      try {
        setLoading(true);
        setError("");

        const guest_id = localStorage.getItem("guest_id");

        const res = await api.get(`/orders/${orderId}/detail/`, {
          params: guest_id ? { guest_id } : {},
        });

        setOrder(res.data);
      } catch (err) {
        console.error("❌ Failed to load order", err.response || err);

        const status = err.response?.status;

        if (status === 403) {
          setError("You are not allowed to view this order.");
        } else if (status === 404) {
          setError("Order not found.");
        } else {
          setError("Failed to load order details.");
        }
      } finally {
        setLoading(false);
      }
    };

    fetchOrder();
  }, [orderId]);

  /* =========================
     UI STATES
     ========================= */

  if (loading) {
    return (
      <div className="order-confirmation">
        <h2>Loading your order…</h2>
      </div>
    );
  }

  if (error) {
    return (
      <div className="order-confirmation">
        <h2>{error}</h2>
        <button onClick={() => navigate("/")}>Go Home</button>
      </div>
    );
  }

  if (!order) {
    return (
      <div className="order-confirmation">
        <h2>Order unavailable.</h2>
      </div>
    );
  }

  const total = Number(order.total_amount || 0).toFixed(2);

  return (
    <div className="order-confirmation">
      <div className="confirmation-container">
        <div className="success-icon">✓</div>

        <h1>Order Confirmed!</h1>
        <p>Your order has been successfully placed.</p>

        <div className="order-details">
          <h3>Order Details</h3>

          <div className="detail-row">
            <span>Order ID:</span>
            <span>#{order.id}</span>
          </div>

          <div className="detail-row">
            <span>Status:</span>
            <span>{order.order_status}</span>
          </div>

          <div className="detail-row">
            <span>Payment:</span>
            <span>{order.payment_status}</span>
          </div>

          <div className="detail-row">
            <span>Total:</span>
            <span>₹{total}</span>
          </div>
        </div>

        <div style={{ marginTop: 30 }}>
          <h2>Track Your Order</h2>
          <OrderTracker order={order} />
        </div>

        <div className="confirmation-actions">
          <button
            className="btn btn-primary"
            onClick={() => navigate("/")}
          >
            Continue Shopping
          </button>
        </div>
      </div>
    </div>
  );
}
