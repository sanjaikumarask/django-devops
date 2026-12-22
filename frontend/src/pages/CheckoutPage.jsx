import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useCart } from "../context/CartContext";
import api from "../services/api";
import "../styles/CheckoutPage.css";

export default function CheckoutPage() {
  const { cartItems, cartTotal, guestId, clearCart } = useCart();
  const navigate = useNavigate();

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [form, setForm] = useState({
    first_name: "",
    email: "",
    phone: "",
    address_line1: "",
    city: "",
    state: "",
    pincode: "",
  });

  // 🚫 Block checkout if cart empty
  useEffect(() => {
    if (!cartItems.length) {
      navigate("/cart");
    }
  }, [cartItems, navigate]);

  const onChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  // 🔧 Normalizers (MATCH BACKEND RULES)
  const normalizePhone = (phone) =>
    phone.replace(/\D/g, "").replace(/^91/, "").replace(/^0/, "");

  const normalizePincode = (pin) => pin.replace(/\D/g, "");

  const loadRazorpay = () =>
    new Promise((resolve) => {
      if (window.Razorpay) return resolve(true);
      const s = document.createElement("script");
      s.src = "https://checkout.razorpay.com/v1/checkout.js";
      s.onload = () => resolve(true);
      s.onerror = () => resolve(false);
      document.body.appendChild(s);
    });

  const submit = async (e) => {
    e.preventDefault();
    if (loading) return;

    setLoading(true);
    setError("");

    try {
      if (!guestId) throw new Error("Guest ID missing");
      if (!cartItems.length) throw new Error("Cart is empty");

      const payload = {
        guest_id: guestId,
        customer_info: {
          first_name: form.first_name.trim(),
          phone: normalizePhone(form.phone),
          address_line1: form.address_line1.trim(),
          city: form.city.trim(),
          state: form.state.trim(),
          pincode: normalizePincode(form.pincode),
        },
      };

      console.log("ORDER PAYLOAD →", payload);

      // 1️⃣ CREATE ORDER (NO RAZORPAY YET)
      const orderRes = await api.post("/orders/create/", payload);
      const orderId = orderRes.data.id;

      // 2️⃣ LOAD RAZORPAY ONLY AFTER ORDER EXISTS
      const razorpayReady = await loadRazorpay();
      if (!razorpayReady) {
        throw new Error("Razorpay failed to load");
      }

      // 3️⃣ CREATE PAYMENT ORDER
      const payRes = await api.post("/payments/create-order/", {
        order_id: orderId,
        guest_id: guestId,
      });

      // 4️⃣ OPEN RAZORPAY
      const rzp = new window.Razorpay({
        key: payRes.data.razorpay_key,
        amount: payRes.data.amount,
        currency: "INR",
        order_id: payRes.data.razorpay_order_id,
        name: "MyStore",
        description: `Order #${orderId}`,
        handler: async (res) => {
          await api.post("/payments/verify/", {
            order_id: orderId,
            guest_id: guestId,
            razorpay_order_id: payRes.data.razorpay_order_id,
            razorpay_payment_id: res.razorpay_payment_id,
            razorpay_signature: res.razorpay_signature,
          });

          clearCart();
          navigate(`/order-confirmation/${orderId}`);
        },
        modal: {
          ondismiss: () => setLoading(false),
        },
      });

      rzp.open();
    } catch (err) {
      console.error("CHECKOUT FAILED →", err);
      setError(
        err.response?.data?.detail ||
        err.message ||
        "Checkout failed"
      );
      setLoading(false);
    }
  };

  return (
    <div className="checkout-page">
      <div className="checkout-container">
        <form className="checkout-form" onSubmit={submit}>
          <h1>Checkout</h1>

          {error && <div className="error-text">{error}</div>}

          <div className="form-section">
            <h3>Customer Details</h3>

            <input name="first_name" placeholder="Full Name" value={form.first_name} onChange={onChange} required />
            <input name="email" placeholder="Email (optional)" value={form.email} onChange={onChange} />
            <input name="phone" placeholder="Phone" value={form.phone} onChange={onChange} required />
          </div>

          <div className="form-section">
            <h3>Shipping Address</h3>

            <input name="address_line1" placeholder="Address" value={form.address_line1} onChange={onChange} required />
            <input name="city" placeholder="City" value={form.city} onChange={onChange} required />
            <input name="state" placeholder="State" value={form.state} onChange={onChange} required />
            <input name="pincode" placeholder="Pincode" value={form.pincode} onChange={onChange} required />
          </div>

          <button className="btn-checkout" disabled={loading}>
            {loading ? "Processing…" : `Pay ₹${cartTotal}`}
          </button>
        </form>
      </div>
    </div>
  );
}
