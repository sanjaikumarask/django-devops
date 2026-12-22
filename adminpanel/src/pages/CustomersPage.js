import React, { useEffect, useState } from "react";
import {
  fetchCustomers,
  fetchCustomer,
  fetchCustomerOrders,
} from "../api/customers";
import "../styles.css";

const CustomersPage = () => {
  const [customers, setCustomers] = useState([]);
  const [search, setSearch] = useState("");
  const [selectedCustomer, setSelectedCustomer] = useState(null);
  const [orders, setOrders] = useState([]);
  const [loadingList, setLoadingList] = useState(true);
  const [loadingDetail, setLoadingDetail] = useState(false);

  useEffect(() => {
    loadCustomers();
  }, [search]);

  const loadCustomers = async () => {
    setLoadingList(true);
    try {
      const data = await fetchCustomers({ search });
      setCustomers(Array.isArray(data) ? data : data.results || []);
    } catch (err) {
      console.error("Failed to load customers", err);
    } finally {
      setLoadingList(false);
    }
  };

  const handleSelectCustomer = async (customer) => {
    setLoadingDetail(true);
    try {
      const [cust, ordersData] = await Promise.all([
        fetchCustomer(customer.id),
        fetchCustomerOrders(customer.id),
      ]);
      setSelectedCustomer(cust);
      setOrders(Array.isArray(ordersData) ? ordersData : ordersData?.results || []);
    } catch (err) {
      console.error("Failed to load customer detail", err);
    } finally {
      setLoadingDetail(false);
    }
  };

  const isGuest = (c) => !c.username;

  return (
    <div className="page">
      <h1 className="page-title">Customers</h1>

      <input
        className="topbar-search"
        placeholder="Search customers by name or email…"
        value={search}
        onChange={(e) => setSearch(e.target.value)}
      />

      <div className="orders-layout">
        {/* LEFT — CUSTOMER LIST */}
        <div className="panel">
          {loadingList ? (
            <div>Loading customers…</div>
          ) : customers.length === 0 ? (
            <div>No customers found.</div>
          ) : (
            <table className="table">
              <thead>
                <tr>
                  <th>Customer</th>
                  <th>Email</th>
                  <th>Orders</th>
                  <th>Total Spent</th>
                </tr>
              </thead>
              <tbody>
                {customers.map((c) => (
                  <tr
                    key={c.id}
                    onClick={() => handleSelectCustomer(c)}
                    className={
                      selectedCustomer?.id === c.id
                        ? "row-selected"
                        : "row-clickable"
                    }
                  >
                    <td>
                      <strong>
                        {c.username || "Guest Customer"}
                      </strong>
                      <div className="text-muted">
                        {c.username ? "Registered" : "Guest"} · ID #{c.id}
                      </div>
                    </td>
                    <td>{c.email || "—"}</td>
                    <td>
                      {c.total_orders != null ? c.total_orders : "—"}
                    </td>
                    <td>
                      {c.total_spent != null
                        ? `₹ ${Number(c.total_spent).toLocaleString()}`
                        : "—"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>

        {/* RIGHT — CUSTOMER DETAILS */}
        <div className="panel">
          {loadingDetail ? (
            <div>Loading customer…</div>
          ) : !selectedCustomer ? (
            <div>Select a customer to view details</div>
          ) : (
            <>
              <h2 style={{ marginTop: 0 }}>
                {selectedCustomer.username || "Guest Customer"}
              </h2>

              <div className="detail-row">
                <strong>Type:</strong>{" "}
                {selectedCustomer.username ? "Registered" : "Guest"}
              </div>

              <div className="detail-row">
                <strong>Email:</strong>{" "}
                {selectedCustomer.email || "—"}
              </div>

              {selectedCustomer.date_joined && (
                <div className="detail-row">
                  <strong>Joined:</strong>{" "}
                  {new Date(
                    selectedCustomer.date_joined
                  ).toLocaleDateString()}
                </div>
              )}

              <div className="detail-row">
                <strong>Total Orders:</strong>{" "}
                {selectedCustomer.total_orders != null
                  ? selectedCustomer.total_orders
                  : "—"}
              </div>

              <div className="detail-row">
                <strong>Total Spent:</strong>{" "}
                {selectedCustomer.total_spent != null
                  ? `₹ ${Number(
                      selectedCustomer.total_spent
                    ).toLocaleString()}`
                  : "—"}
              </div>

              <div className="detail-row">
                <strong>Last Order:</strong>{" "}
                {selectedCustomer.last_order_at
                  ? new Date(
                      selectedCustomer.last_order_at
                    ).toLocaleString()
                  : "—"}
              </div>

              {/* ORDERS */}
              <div className="detail-block" style={{ marginTop: 20 }}>
                <strong>Orders</strong>

                {orders.length === 0 ? (
                  <div style={{ marginTop: 8 }}>
                    No orders for this customer.
                  </div>
                ) : (
                  <table
                    className="table compact"
                    style={{ marginTop: 10 }}
                  >
                    <thead>
                      <tr>
                        <th>ID</th>
                        <th>Total</th>
                        <th>Status</th>
                        <th>Payment</th>
                        <th>Created</th>
                      </tr>
                    </thead>
                    <tbody>
                      {orders.map((o) => (
                        <tr key={o.id}>
                          <td>#{o.id}</td>
                          <td>₹ {o.total_amount}</td>
                          <td>{o.order_status}</td>
                          <td>{o.payment_status}</td>
                          <td>
                            {new Date(
                              o.created_at
                            ).toLocaleString()}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                )}
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
};

export default CustomersPage;
