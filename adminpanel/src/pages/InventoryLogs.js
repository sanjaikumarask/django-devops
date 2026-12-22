// src/pages/InventoryLogs.js
import React, { useEffect, useState } from "react";
import { fetchInventoryLogs } from "../api/inventory";
import "../styles.css";

const InventoryLogs = () => {
  const [logs, setLogs] = useState([]);
  const [q, setQ] = useState("");

  useEffect(() => {
    load();
  }, [q]);

  const load = async () => {
    try {
      const data = await fetchInventoryLogs({ search: q });
      setLogs(Array.isArray(data) ? data : data.results || []);
    } catch (err) {
      console.error("Failed to load inventory logs", err);
    }
  };

  const formatChange = (n) =>
    n > 0 ? `+${n}` : `${n}`;

  return (
    <div className="page">
      <h2>Inventory Logs</h2>

      <input
        className="topbar-search"
        placeholder="Filter by SKU or product..."
        value={q}
        onChange={(e) => setQ(e.target.value)}
      />

      <div className="card">
        <table className="table">
          <thead>
            <tr>
              <th>Time</th>
              <th>SKU</th>
              <th>Product</th>
              <th>Δ Stock</th>
              <th>Reason</th>
              <th>Ref Type</th>
              <th>Ref ID</th>
            </tr>
          </thead>

          <tbody>
            {logs.map((log) => (
              <tr key={log.id}>
                <td>
                  {new Date(log.created_at).toLocaleString()}
                </td>
                <td>{log.sku}</td>
                <td>{log.product_name}</td>
                <td
                  style={{
                    color:
                      log.change > 0 ? "green" : "red",
                    fontWeight: 600,
                  }}
                >
                  {formatChange(log.change)}
                </td>
                <td>{log.reason || "—"}</td>
                <td>{log.reference_type || "—"}</td>
                <td>{log.reference_id || "—"}</td>
              </tr>
            ))}

            {!logs.length && (
              <tr>
                <td colSpan="7" style={{ textAlign: "center" }}>
                  No inventory logs found
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default InventoryLogs;
