import { useEffect, useState } from "react";
import {
  getPendingPayouts,
  settlePayout,
  failPayout,
  retryPayout,
} from "../api/ledger";

export default function PayoutsPendingPage() {
  const [rows, setRows] = useState([]);
  const [loading, setLoading] = useState(true);
  const [activeRow, setActiveRow] = useState(null);

  async function load() {
    setLoading(true);
    try {
      const data = await getPendingPayouts();
      setRows(Array.isArray(data) ? data : data?.results || []);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  if (loading) return <div className="page"><p>Loading payouts...</p></div>;

  return (
    <div className="page">
      <h2 className="page-title">Pending Vendor Payouts</h2>
      <p style={{ color: '#666', marginBottom: 20 }}>
        Review and settle completed vendor earnings.
      </p>

      <div className="card">
        <table className="table">
          <thead>
            <tr>
              <th>Ledger</th>
              <th>Vendor</th>
              <th>Order</th>
              <th>Amount</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            {rows.length === 0 && (
              <tr>
                <td colSpan="5" style={{ textAlign: 'center', padding: '20px' }}>No pending payouts found.</td>
              </tr>
            )}
            {rows.map((r) => (
              <tr key={r.ledger_id}>
                <td style={{ fontFamily: 'monospace' }}>#{r.ledger_id}</td>
                <td>{r.vendor_name}</td>
                <td>#{r.vendor_order_id}</td>
                <td style={{ fontWeight: '600' }}>₹{r.net_amount}</td>
                <td>
                  <div style={{ display: 'flex', gap: '8px' }}>
                    <button
                      onClick={() => setActiveRow(r)}
                      className="btn btn-primary"
                      style={{ padding: '4px 12px', fontSize: '13px' }}
                    >
                      Settle
                    </button>
                    <button
                      onClick={async () => {
                        try {
                          await retryPayout(r.ledger_id);
                          load();
                        } catch (e) {
                          alert("Retry failed: " + (e?.response?.data?.detail || e?.response?.data?.error || e.message));
                        }
                      }}
                      className="btn btn-secondary"
                      style={{ padding: '4px 12px', fontSize: '13px' }}
                    >
                      Retry
                    </button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {activeRow && (
        <SettleModal
          row={activeRow}
          onClose={() => setActiveRow(null)}
          onSuccess={() => {
            setActiveRow(null);
            load();
          }}
        />
      )}
    </div>
  );
}

function SettleModal({ row, onClose, onSuccess }) {
  const [reference, setReference] = useState("");
  const [reason, setReason] = useState("");

  async function settle() {
    try {
      await settlePayout(row.ledger_id, reference);
      onSuccess();
    } catch (e) {
      alert("Failed to settle: " + (e.response?.data?.error || e.message));
    }
  }

  async function fail() {
    try {
      await failPayout(row.ledger_id, reason);
      onSuccess();
    } catch (e) {
      alert("Failed to mark as failed: " + (e.response?.data?.error || e.message));
    }
  }

  return (
    <div style={{
      position: 'fixed', top: 0, left: 0, right: 0, bottom: 0,
      backgroundColor: 'rgba(0,0,0,0.5)',
      display: 'flex', alignItems: 'center', justifyContent: 'center',
      zIndex: 1000
    }}>
      <div className="card" style={{ width: '400px', padding: '24px' }}>
        <h3 style={{ marginBottom: '8px' }}>Settle Payout #{row.ledger_id}</h3>
        <p style={{ color: '#666', fontSize: '14px', marginBottom: '20px' }}>Vendor: {row.vendor_name}</p>

        <label style={{ display: 'block', fontSize: '13px', fontWeight: 'bold', marginBottom: '6px' }}>
          Settlement Reference (UTR / NEFT)
        </label>
        <input
          style={{ width: '100%', padding: '8px', border: '1px solid #ddd', borderRadius: '6px', marginBottom: '16px' }}
          value={reference}
          onChange={(e) => setReference(e.target.value)}
          placeholder="Ex: UTR123456789"
        />

        <div style={{ display: 'flex', gap: '8px', marginBottom: '24px' }}>
          <button onClick={settle} className="btn btn-primary" style={{ flex: 1, backgroundColor: '#22c55e' }}>Confirm</button>
          <button onClick={onClose} className="btn btn-secondary" style={{ flex: 1 }}>Cancel</button>
        </div>

        <hr style={{ border: '0', borderTop: '1px solid #eee', margin: '20px 0' }} />

        <label style={{ display: 'block', fontSize: '13px', fontWeight: 'bold', marginBottom: '6px', color: '#ef4444' }}>
          Mark as Failed
        </label>
        <input
          style={{ width: '100%', padding: '8px', border: '1px solid #ddd', borderRadius: '6px', marginBottom: '12px' }}
          placeholder="Failure reason"
          value={reason}
          onChange={(e) => setReason(e.target.value)}
        />
        <button
          onClick={fail}
          className="btn btn-danger"
          style={{ width: '100%' }}
        >
          Mark Failed
        </button>
      </div>
    </div>
  );
}
