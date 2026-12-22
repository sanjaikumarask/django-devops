// src/pages/Inventory.js
import React, { useEffect, useState } from "react";
import {
  fetchInventoryItems,
  updateInventoryItem,
} from "../api/inventory";
import "../styles.css";

const Inventory = () => {
  const [items, setItems] = useState([]);
  const [q, setQ] = useState("");
  const [updatingId, setUpdatingId] = useState(null);
  const [editStock, setEditStock] = useState({});

  useEffect(() => {
    load();
  }, [q]);

  const load = async () => {
    try {
      const data = await fetchInventoryItems({ search: q });
      setItems(Array.isArray(data) ? data : data.results || []);
    } catch (err) {
      console.error("Failed to load inventory", err);
    }
  };

  const handleSave = async (item) => {
    const raw = editStock[item.id];
    if (raw === undefined || raw === "") return;

    const newTotal = Number(raw);
    if (!Number.isInteger(newTotal) || newTotal < 0) {
      alert("Stock must be a non-negative integer");
      return;
    }

    setUpdatingId(item.id);

    try {
      await updateInventoryItem(item.id, { total_stock: newTotal });
      setEditStock((p) => {
        const c = { ...p };
        delete c[item.id];
        return c;
      });
      await load();
    } catch (err) {
      console.error("Stock update failed", err);
      alert("Failed to update stock");
    } finally {
      setUpdatingId(null);
    }
  };

  return (
    <div className="page">
      <h2>Inventory</h2>

      <input
        className="topbar-search"
        placeholder="Search by SKU or product..."
        value={q}
        onChange={(e) => setQ(e.target.value)}
      />

      <div className="card">
        <table className="table">
          <thead>
            <tr>
              <th>SKU</th>
              <th>Product</th>
              <th>Total</th>
              <th>Reserved</th>
              <th>Sold</th>
              <th>Available</th>
              <th>Edit Total</th>
              <th></th>
            </tr>
          </thead>

          <tbody>
            {items.map((it) => (
              <tr key={it.id}>
                <td>{it.sku}</td>
                <td>{it.product_name}</td>
                <td>{it.total_stock}</td>
                <td>{it.reserved_stock}</td>
                <td>{it.sold_stock}</td>
                <td>{it.available_stock}</td>
                <td>
                  <input
                    type="number"
                    min="0"
                    style={{ width: 80 }}
                    value={editStock[it.id] ?? it.total_stock}
                    disabled={updatingId === it.id}
                    onChange={(e) =>
                      setEditStock((p) => ({
                        ...p,
                        [it.id]: e.target.value,
                      }))
                    }
                  />
                </td>
                <td>
                  <button
                    className="topbar-button"
                    disabled={updatingId === it.id}
                    onClick={() => handleSave(it)}
                  >
                    {updatingId === it.id ? "Saving…" : "Save"}
                  </button>
                </td>
              </tr>
            ))}

            {!items.length && (
              <tr>
                <td colSpan="8" style={{ textAlign: "center" }}>
                  No inventory found
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default Inventory;
