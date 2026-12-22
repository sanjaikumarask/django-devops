import React from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useCart } from "../context/CartContext";
import "../styles/Header.css";



const Header = () => {
  const { user, logout } = useAuth();
  const { cartCount } = useCart();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <header className="site-header">
      <div className="header-inner">
        {/* ✅ LOGO */}
        <Link to="/" className="logo">
          MyStore
        </Link>

        {/* ✅ NAVIGATION */}
        <nav className="nav-links">
          <Link to="/">Home</Link>
          <Link to="/products">Products</Link>
        </nav>

        {/* ✅ RIGHT ACTIONS */}
        <div className="header-actions">
          {/* ✅ CART ICON WITH LIVE COUNT */}
          <Link to="/cart" className="cart-btn">
            🛒
            {cartCount > 0 && (
              <span className="cart-badge">{cartCount}</span>
            )}
          </Link>

          {/* ✅ AUTH BUTTONS */}
          {user ? (
            <button onClick={handleLogout} className="logout-btn">
              Logout
            </button>
          ) : (
            <Link to="/login" className="login-btn">
              Login
            </Link>
          )}
        </div>
      </div>
    </header>
  );
};

export default Header;
