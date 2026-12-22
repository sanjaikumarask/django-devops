import React, { useEffect, useState } from "react";
import { fetchDashboardData, fetchSystemStats } from "../api/dashboard";
import { fetchCategorySales, fetchCategoryDistribution } from "../api/analytics";
import StatCard from "../layout/StatCard";
import "../styles.css";

export default function AnalyticsPage() {
  const [dashboard, setDashboard] = useState(null);
  const [stats, setStats] = useState(null);
  const [catSales, setCatSales] = useState([]);
  const [catDist, setCatDist] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    loadAnalytics();
  }, []);

  const loadAnalytics = async () => {
    setLoading(true);
    setError("");

    try {
      const [dbRes, statsRes, salesRes, distRes] = await Promise.all([
        fetchDashboardData(),
        fetchSystemStats(),
        fetchCategorySales(),
        fetchCategoryDistribution(),
      ]);
      setDashboard(dbRes);
      setStats(statsRes);
      setCatSales(Array.isArray(salesRes) ? salesRes : salesRes?.results || []);
      setCatDist(Array.isArray(distRes) ? distRes : distRes?.results || []);
    } catch (err) {
      console.error("AnalyticsPage error:", err);
      setError("Failed to load analytics data.");
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <div className="page">Loading analytics…</div>;

  if (error)
    return (
      <div className="page">
        <h1 className="page-title">Analytics</h1>
        <div className="error-box">
          {error}
          <br />
          Backend endpoints used:
          <br />
          • /api/admin/dashboard/
          <br />
          • /api/admin/system-stats/
          <br />
          • /api/analytics/categories/sales/
          <br />
          • /api/analytics/categories/distribution/
        </div>
        <button onClick={loadAnalytics}>Retry</button>
      </div>
    );

  if (!dashboard || !stats)
    return <div className="page">No analytics data found.</div>;

  const {
    total_revenue = 0,
    paid_orders = 0,
    total_customers = 0,
    total_vendors = 0,
    active_coupons = 0,
    active_promotions = 0,
    total_wishlist_items = 0,
  } = dashboard;

  const {
    chart_data = [],
    total_products = 0,
    new_users_last_30 = 0,
  } = stats;

  return (
    <div className="page">
      <h1 className="page-title">Analytics</h1>

      <div className="stat-grid">
        <StatCard
          label="Total Revenue"
          value={`₹ ${Number(total_revenue).toFixed(2)}`}
          accent="green"
        />
        <StatCard
          label="Paid Orders"
          value={paid_orders}
          accent="blue"
        />
        <StatCard
          label="Total Customers"
          value={total_customers}
          accent="orange"
        />
        <StatCard
          label="Total Products"
          value={total_products}
          accent="red"
        />
      </div>

      <div className="stat-grid" style={{ marginTop: 20 }}>
        <StatCard
          label="Active Coupons"
          value={active_coupons}
          accent="yellow"
        />
        <StatCard
          label="Active Promotions"
          value={active_promotions}
          accent="indigo"
        />
        <StatCard
          label="Wishlist Items"
          value={total_wishlist_items}
          accent="pink"
        />
        <StatCard
          label="Total Vendors"
          value={total_vendors}
          accent="cyan"
        />
      </div>

      <div className="panel" style={{ marginTop: 20 }}>
        <h2>Daily Performance (Last 30 Days)</h2>

        {chart_data.length === 0 ? (
          <div>No analytics data found.</div>
        ) : (
          <table className="table">
            <thead>
              <tr>
                <th>Date</th>
                <th>Revenue</th>
                <th>Orders</th>
              </tr>
            </thead>
            <tbody>
              {chart_data.map((row, i) => (
                <tr key={i}>
                  <td>{row.created_at__date || row.date}</td>
                  <td>₹ {Number(row.revenue || 0).toFixed(2)}</td>
                  <td>{row.orders}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      <div className="stat-grid" style={{ marginTop: 20 }}>
        <div className="panel" style={{ flex: 1 }}>
          <h2>Category Sales</h2>
          <table className="table">
            <thead>
              <tr>
                <th>Category</th>
                <th>Revenue</th>
                <th>Units</th>
              </tr>
            </thead>
            <tbody>
              {catSales.map((c, i) => (
                <tr key={i}>
                  <td>{c.product__category__name || "Uncategorized"}</td>
                  <td>₹ {Number(c.total_revenue || 0).toFixed(2)}</td>
                  <td>{c.total_qty}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="panel" style={{ flex: 1 }}>
          <h2>Category Distribution</h2>
          <table className="table">
            <thead>
              <tr>
                <th>Category</th>
                <th>Products</th>
              </tr>
            </thead>
            <tbody>
              {catDist.map((c, i) => (
                <tr key={i}>
                  <td>{c.name}</td>
                  <td>{c.product_count}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
