import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { getVendorDashboard } from "../services/vendorApi";

import StatCard from "../components/StatCard";
import OrderSummary from "../components/OrderSummary";
import PaymentSummary from "../components/PaymentSummary";
import RecentOrders from "../components/RecentOrders";
import Card from "../components/Card";

/**
 * Keep this shape explicit.
 * If backend changes, we adapt here — not in render logic.
 */
const INITIAL_DASHBOARD = {
  kpis: {},
  charts: {
    sales: [],
  },
  recent_orders: [],
};

export default function Dashboard() {
  const [dashboard, setDashboard] = useState(INITIAL_DASHBOARD);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let mounted = true;

    async function loadDashboard() {
      setLoading(true);
      setError("");

      try {
        const data = await getVendorDashboard("7d");
        if (!mounted) return;

        setDashboard({
          kpis: data?.kpis ?? {},
          charts: {
            sales: Array.isArray(data?.charts?.sales)
              ? data.charts.sales
              : [],
          },
          recent_orders: Array.isArray(data?.needs_action_orders)
            ? data.needs_action_orders
            : [],
        });
      } catch (err) {
        console.error("Vendor dashboard load failed:", err);
        if (mounted) {
          setError("Failed to load dashboard");
        }
      } finally {
        if (mounted) {
          setLoading(false);
        }
      }
    }

    loadDashboard();

    return () => {
      mounted = false;
    };
  }, []);

  if (loading) {
    return (
      <div className="text-gray-500">
        Loading dashboard…
      </div>
    );
  }

  if (error) {
    return (
      <div className="text-red-600">
        {error}
      </div>
    );
  }

  /**
   * KPI DATA
   * Flat. Explicit. Predictable.
   * Anything fancier becomes unmaintainable fast.
   */
  const stats = [
    {
      label: "Total Orders",
      value: dashboard.kpis.total_orders ?? 0,
    },
    {
      label: "Total Sell",
      value: `₹${Number(dashboard.kpis.revenue ?? dashboard.kpis.total_revenue ?? 0).toFixed(2)}`,
    },
    {
      label: "Total Products",
      value: dashboard.kpis.total_products ?? 0,
    },
  ];

  return (
    <div className="space-y-8">
      {/* HEADER */}
      <div>
        <h1 className="text-2xl font-semibold text-gray-900">
          Seller Dashboard
        </h1>
        <p className="text-sm text-gray-500">
          Overview of your store performance
        </p>
      </div>

      {/* KPI GRID */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
        {stats.map((stat) => (
          <StatCard key={stat.label} {...stat} />
        ))}
      </div>

      {/* SUMMARY GRID */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card title="Order Summary">
          <OrderSummary kpis={dashboard.kpis} />
        </Card>

        <Card title="Payment Summary">
          <PaymentSummary data={dashboard.charts.sales} />
        </Card>
      </div>

      {/* RECENT ORDERS */}
      <Card
        title="Recent Orders"
        action={
          <Link
            to="/vendor/orders"
            className="text-sm font-medium text-purple-600"
          >
            See all
          </Link>
        }
      >
        <RecentOrders orders={dashboard.recent_orders} />
      </Card>
    </div>
  );
}
