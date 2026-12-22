import React from "react";
import { NavLink } from "react-router-dom";

const links = [
  { to: "/dashboard", label: "Dashboard", icon: "📊" },

  // Operations
  { to: "/orders", label: "Orders", icon: "🧾" },
  { to: "/vendors", label: "Vendors", icon: "🏪" },

  // Catalog
  { to: "/products", label: "Products", icon: "📦" },
  { to: "/categories", label: "Categories", icon: "📂" },
  { to: "/inventory", label: "Inventory", icon: "📥" },
  { to: "/inventory-logs", label: "Inventory Logs", icon: "📜" },

  // Customers & Support
  { to: "/customers", label: "Customers", icon: "👥" },
  { to: "/tickets", label: "Support Tickets", icon: "🎫", end: true },
  { to: "/reviews", label: "Reviews", icon: "⭐" },

  { to: "/payouts/pending", label: "Vendor Payouts", icon: "💰" },

  // Financials
  { to: "/invoices", label: "Invoices", icon: "🧾" },
  { to: "/payments", label: "Payments", icon: "💳" },
  { to: "/refunds", label: "Refunds", icon: "💸" },
  // Marketing
  { to: "/promotions", label: "Promotions", icon: "📢" },
  { to: "/coupons", label: "Coupons", icon: "🎟️" },

  // Insights
  { to: "/analytics", label: "Analytics", icon: "📈" },
];

const Sidebar = () => {
  return (
    <aside className="sidebar">
      <div className="sidebar-brand">
        <div className="brand-logo">SK</div>
        <div className="brand-text">Admin Panel</div>
      </div>

      <nav className="sidebar-nav">
        {links.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            end={item.end}
            className={({ isActive }) =>
              `sidebar-link ${isActive ? "active" : ""}`
            }
          >
            <span className="sidebar-icon">{item.icon}</span>
            <span>{item.label}</span>
          </NavLink>
        ))}
      </nav>
    </aside>
  );
};

export default Sidebar;
