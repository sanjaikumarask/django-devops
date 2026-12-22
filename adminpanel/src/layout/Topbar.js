import React, { useContext } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { AuthContext } from "../context/AuthContext";
import "../styles.css";

const PAGE_TITLES = {
  "/dashboard": "Dashboard",
  "/orders": "Orders",
  "/vendors": "Vendors",
  "/products": "Products",
  "/categories": "Categories",
  "/inventory-logs": "Inventory Logs",
  "/inventory": "Inventory",
  "/customers": "Customers",
  "/tickets": "Support Tickets",
  "/reviews": "Reviews",
  "/payouts": "Vendor Payouts",
  "/invoices": "Invoices",
  "/payments": "Payments",
  "/refunds": "Refunds",
  "/promotions": "Promotions",
  "/coupons": "Coupons",
  "/analytics": "Analytics",
};

const Topbar = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const { logout, user } = useContext(AuthContext);

  const page = Object.keys(PAGE_TITLES).find((key) =>
    location.pathname.startsWith(key)
  );
  const title = PAGE_TITLES[page] || "Admin Dashboard";

  return (
    <header className="topbar">
      <div className="topbar-left">
        <h1 className="topbar-title">{title}</h1>
        <span className="topbar-subtitle">Store Administration</span>
      </div>

      <div className="topbar-right">
        <button className="topbar-button" onClick={() => navigate("/products/add")}>
          + Add Product
        </button>

        <div className="topbar-avatar">
          {user?.username ? user.username[0].toUpperCase() : "A"}
        </div>

        <button className="topbar-logout" onClick={() => logout()}>
          Logout
        </button>
      </div>
    </header>
  );
};

export default Topbar;
