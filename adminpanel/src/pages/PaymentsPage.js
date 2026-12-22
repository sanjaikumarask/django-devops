import React, { useEffect, useState } from "react";
import { fetchPayments } from "../api/financials";

const PaymentsPage = () => {
  const [list, setList] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => { load(); }, []);

  const load = async () => {
    setLoading(true);
    try {
      const data = await fetchPayments();
      setList(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page">
      <h2>Payments</h2>

      {loading ? <p>Loading...</p> : (
        <div className="card" style={{ marginTop: 20 }}>
          <table className="table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Order #</th>
                <th>Customer</th>
                <th>Gateway</th>
                <th>Txn ID</th>
                <th>Status</th>
                <th>Amount</th>
                <th>Date</th>
              </tr>
            </thead>
            <tbody>
              {list.length === 0 && (
                <tr>
                  <td colSpan="8" style={{ textAlign: 'center', padding: '20px' }}>No payments found.</td>
                </tr>
              )}
              {list.map(p => (
                <tr key={p.id}>
                  <td>{p.id}</td>
                  <td>#{p.order_id}</td>
                  <td>{p.customer_email || 'Guest'}</td>
                  <td>{p.gateway}</td>
                  <td>{p.gateway_payment_id || "-"}</td>
                  <td>
                    <span style={{ 
                      padding: "4px 8px", 
                      borderRadius: 4, 
                      backgroundColor: p.status === 'SUCCESS' ? '#e6fffa' : p.status === 'PENDING' ? '#fffaf0' : '#ffe4e6',
                      color: p.status === 'SUCCESS' ? '#276749' : p.status === 'PENDING' ? '#c05621' : '#e53e3e',
                      fontSize: 12,
                      fontWeight: 'bold'
                    }}>
                      {p.status}
                    </span>
                  </td>
                  <td>₹{p.amount}</td>
                  <td>{new Date(p.created_at).toLocaleString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};

export default PaymentsPage;
