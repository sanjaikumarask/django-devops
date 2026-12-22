// src/pages/DashboardPage.js
import React, { useEffect, useState, useCallback } from "react";
import { fetchDashboardData, fetchSystemStats } from "../api/dashboard";
import { useNotifications } from "../api/useNotifications";
import "../styles.css";

const DashboardPage = () => {
  const [metrics, setMetrics] = useState(null);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [refreshFlag, setRefreshFlag] = useState(0);

  const loadData = useCallback(async () => {
    try {
      setLoading(true);
      const [dashboardData, systemStats] = await Promise.all([
        fetchDashboardData(),
        fetchSystemStats()
      ]);
      setMetrics(dashboardData);
      setStats(systemStats);
    } catch (err) {
      console.error("Failed to load metrics", err);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadData();
  }, [loadData, refreshFlag]);

  useNotifications((msg) => {
    if (msg.type === "order.created" || msg.topic === "order.created") {
      setRefreshFlag((v) => v + 1);
    }
    if (msg.type === "ticket.created") {
      alert(`[New Support Ticket] #${msg.ticket_id} - ${msg.subject}`);
    }
    if (msg.type === "ticket.reply") {
      alert(`[Customer Reply] Ticket #${msg.ticket_id} - ${msg.message}`);
    }
    if (msg.type === "contact.created") {
      alert(`[New Contact Us Message] ${msg.subject}`);
    }
  });

  if (loading || !metrics || !stats) {
    return <div className="page">Loading dashboard...</div>;
  }

  return (
    <div className="page">
      <h1 className="page-title">Dashboard</h1>

      <div className="stat-grid">
        <div className="stat-card">
          <div className="stat-label">Today's Revenue</div>
          <div className="stat-value">₹ {Number(metrics.today_revenue || 0).toFixed(2)}</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">Paid Orders</div>
          <div className="stat-value">{metrics.paid_orders}</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">Total Customers</div>
          <div className="stat-value">{metrics.total_customers}</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">Total Vendors</div>
          <div className="stat-value">{metrics.total_vendors}</div>
        </div>
      </div>

      <div className="stat-grid" style={{ marginTop: '20px' }}>
        <div className="stat-card" style={{ borderColor: '#f59e0b' }}>
          <div className="stat-label">Active Coupons</div>
          <div className="stat-value" style={{ color: '#f59e0b' }}>{metrics.active_coupons}</div>
        </div>
        <div className="stat-card" style={{ borderColor: '#3b82f6' }}>
          <div className="stat-label">Active Promotions</div>
          <div className="stat-value" style={{ color: '#3b82f6' }}>{metrics.active_promotions}</div>
        </div>
        <div className="stat-card" style={{ borderColor: '#ec4899' }}>
          <div className="stat-label">Wishlist Items</div>
          <div className="stat-value" style={{ color: '#ec4899' }}>{metrics.total_wishlist_items}</div>
        </div>
      </div>

      <div className="stat-grid" style={{ marginTop: '20px' }}>
        <div className="stat-card" style={{ borderColor: '#ef4444' }}>
          <div className="stat-label">Pending Vendors</div>
          <div className="stat-value" style={{ color: '#ef4444' }}>{metrics.pending_vendor_approvals}</div>
        </div>
        <div className="stat-card" style={{ borderColor: '#ef4444' }}>
          <div className="stat-label">Pending Products</div>
          <div className="stat-value" style={{ color: '#ef4444' }}>{metrics.pending_product_approvals}</div>
        </div>
      </div>

      <div className="panel" style={{ marginTop: '30px' }}>
        <h2>Daily Revenue (last 30 days)</h2>
        <div className="daily-list">
          {(stats.chart_data || []).map((d) => (
            <div key={d.created_at__date} className="daily-row">
              <span>{d.created_at__date}</span>
              <span>₹ {Number(d.revenue || 0).toFixed(2)}</span>
              <span>{d.orders} orders</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default DashboardPage;
