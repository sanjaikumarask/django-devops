import React from "react";
import { Link } from "react-router-dom";
import { useCart } from "../context/CartContext";
import fallbackImage from "../assets/products/fallback.jpg";
import "../styles/CartPage.css";

const CartPage = () => {
  const {
    cartItems,
    cartTotal,
    cartLoaded,
    updateItem,
    removeItem,
    clearCart,
  } = useCart();

  const currency = (v) =>
    new Intl.NumberFormat("en-IN", {
      style: "currency",
      currency: "INR",
    }).format(Number(v) || 0);

  if (!cartLoaded) {
    return (
      <div className="cart-page">
        <h2>Loading cart…</h2>
      </div>
    );
  }

  if (cartItems.length === 0) {
    return (
      <div className="cart-page">
        <div className="cart-empty">
          <h2>Your cart is empty</h2>
          <Link to="/products" className="btn-checkout">
            Continue Shopping
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="cart-page">
      <div className="cart-container">
        <h1>Shopping Cart</h1>

        <div className="cart-items">
          {cartItems.map((item) => {
            const subtotal = item.price * item.quantity;

            return (
              <div key={item.id} className="cart-item">
                <img
                  className="cart-item-image"
                  src={item.image || fallbackImage}
                  alt={item.name}
                  onError={(e) => (e.currentTarget.src = fallbackImage)}
                />

                <div className="cart-item-info">
                  <h3>{item.name}</h3>
                  <p className="cart-item-price">
                    {currency(item.price)}
                  </p>

                  <div className="cart-qty-controls">
                    <button
                      className="qty-btn"
                      disabled={item.quantity <= 1}
                      onClick={() =>
                        updateItem(item.id, item.quantity - 1)
                      }
                    >
                      −
                    </button>

                    <span className="qty-value">
                      {item.quantity}
                    </span>

                    <button
                      className="qty-btn"
                      onClick={() =>
                        updateItem(item.id, item.quantity + 1)
                      }
                    >
                      +
                    </button>
                  </div>

                  <button
                    className="remove-item-btn"
                    onClick={() => removeItem(item.id)}
                  >
                    Remove
                  </button>
                </div>

                <div className="cart-item-total">
                  {currency(subtotal)}
                </div>
              </div>
            );
          })}
        </div>

        <div className="cart-summary">
          <h3>Order Summary</h3>

          <div className="summary-row">
            <span>Total</span>
            <span>{currency(cartTotal)}</span>
          </div>

          <div className="cart-actions">
            <button
              className="btn-checkout"
              onClick={clearCart}
            >
              Clear Cart
            </button>

            <Link to="/checkout" className="btn-checkout">
              Checkout
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
};

export default CartPage;
