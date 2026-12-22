import React, { useEffect, useState } from "react";
import { fetchRefunds, markRefundSuccess, markRefundFailed } from "../api/financials";

const RefundsPage = () => {
  const [list, setList] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => { load(); }, []);

  const load = async () => {
    setLoading(true);
    try {
      const data = await fetchRefunds();
      setList(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const handleAction = async (id, actionStr) => {
    if (!window.confirm(`Are you sure you want to mark this refund as ${actionStr.toUpperCase()}?`)) return;
    
    try {
      if (actionStr === "success") {
        await markRefundSuccess(id);
      } else {
        await markRefundFailed(id);
      }
      load();
    } catch (e) {
      alert("Failed to update refund status. " + (e.response?.data?.error || ""));
      console.error(e);
    }
  };

  return (
    <div className="page">
      <h2>Refund Processing Tracker</h2>
      <p style={{ color: '#666', marginTop: 8, marginBottom: 20 }}>
        Manage and track refunds. Any refunds initiated will normally be PENDING until confirmed by gateway webhooks.
      </p>

      {loading ? <p>Loading...</p> : (
        <div className="card">
          <table className="table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Payment ID</th>
                <th>Reason</th>
                <th>Gateway Txn #</th>
                <th>Status</th>
                <th>Amount</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {list.length === 0 && (
                <tr>
                  <td colSpan="7" style={{ textAlign: 'center', padding: '20px' }}>No refunds found.</td>
                </tr>
              )}
              {list.map(r => (
                <tr key={r.id}>
                  <td>{r.id}</td>
                  <td>#{r.payment_id}</td>
                  <td>{r.reason}</td>
                  <td>{r.gateway_refund_id || "-"}</td>
                  <td>
                    <span style={{ 
                      padding: "4px 8px", 
                      borderRadius: 4, 
                      backgroundColor: r.status === 'SUCCESS' ? '#e6fffa' : r.status === 'PENDING' ? '#fffaf0' : '#ffe4e6',
                      color: r.status === 'SUCCESS' ? '#276749' : r.status === 'PENDING' ? '#c05621' : '#e53e3e',
                      fontSize: 12,
                      fontWeight: 'bold'
                    }}>
                      {r.status}
                    </span>
                  </td>
                  <td>₹{r.amount}</td>
                  <td>
                    {r.status === "PENDING" ? (
                      <div style={{ display: 'flex', gap: '8px' }}>
                        <button 
                          style={{
                            backgroundColor: '#38a169', color: 'white', padding: '4px 10px', 
                            borderRadius: '6px', border: 'none', cursor: 'pointer', fontSize: 13
                          }}
                          onClick={() => handleAction(r.id, "success")}
                        >
                          Mark Success
                        </button>
                        <button 
                          style={{
                            backgroundColor: '#e53e3e', color: 'white', padding: '4px 10px', 
                            borderRadius: '6px', border: 'none', cursor: 'pointer', fontSize: 13
                          }}
                          onClick={() => handleAction(r.id, "failed")}
                        >
                          Mark Failed
                        </button>
                      </div>
                    ) : (
                      "-"
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};

export default RefundsPage;
