import { useEffect, useState } from "react";
import { getVendorEarnings } from "../services/vendorApi";

export default function Earnings() {
  const [summary, setSummary] = useState({
    total_earned: 0,
    pending_payout: 0,
    settled_amount: 0,
  });
  const [entries, setEntries] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function load() {
      try {
        const res = await getVendorEarnings();

        const ledger = Array.isArray(res.entries)
          ? res.entries
          : Array.isArray(res.ledger)
          ? res.ledger
          : [];

        const settled = res.settled_amount !== undefined
          ? Number(res.settled_amount || 0)
          : ledger
              .filter((l) => l.status === "SETTLED")
              .reduce((sum, l) => sum + Number(l.net_amount || 0), 0);

        setSummary({
          total_earned: Number(res.total_earned || 0),
          pending_payout: Number(res.pending_payout || 0),
          settled_amount: settled,
        });

        setEntries(ledger);
      } catch (e) {
        setError("Failed to load earnings");
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  if (loading) return <p>Loading earnings…</p>;
  if (error) return <p style={{ color: "red" }}>{error}</p>;

  return (
    <div>
      <h2>Earnings</h2>

      {/* SUMMARY */}
      <div style={{ display: "flex", gap: 24, marginBottom: 24 }}>
        <div>
          <h4>Total Earned</h4>
          <p style={{ color: "green", fontSize: 18 }}>
            ₹{summary.total_earned}
          </p>
        </div>

        <div>
          <h4>Pending Payout</h4>
          <p style={{ color: "orange", fontSize: 18 }}>
            ₹{summary.pending_payout}
          </p>
        </div>

        <div>
          <h4>Settled</h4>
          <p style={{ color: "gray", fontSize: 18 }}>
            ₹{summary.settled_amount}
          </p>
        </div>
      </div>

      {/* LEDGER TABLE */}
      <h3>Settlement History</h3>

      {entries.length === 0 ? (
        <p>No settlements yet.</p>
      ) : (
        <table border="1" cellPadding="8">
          <thead>
            <tr>
              <th>Order ID</th>
              <th>Gross</th>
              <th>Commission</th>
              <th>Net</th>
              <th>Status</th>
              <th>Date</th>
            </tr>
          </thead>
          <tbody>
            {entries.map((l) => (
              <tr key={l.id}>
                <td>{l.vendor_order_id}</td>
                <td>₹{l.gross_amount}</td>
                <td>₹{l.commission_amount}</td>
                <td>₹{l.net_amount}</td>
                <td>
                  {l.status === "SETTLED" ? (
                    <span style={{ color: "green" }}>SETTLED</span>
                  ) : l.status === "FAILED" ? (
                    <span style={{ color: "red" }}>FAILED</span>
                  ) : (
                    <span style={{ color: "orange" }}>PENDING</span>
                  )}
                </td>
                <td>{new Date(l.created_at).toLocaleString()}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
