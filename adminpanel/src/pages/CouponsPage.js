import React, { useEffect, useState } from "react";
import { fetchCoupons, createCoupon, deleteCoupon } from "../api/marketing";

const CouponsPage = () => {
  const [list, setList] = useState([]);
  const [form, setForm] = useState({ code: "", value: "" });
  const [error, setError] = useState("");

  useEffect(() => { load(); }, []);

  const load = async () => {
    try {
      const data = await fetchCoupons();
      setList(Array.isArray(data) ? data : data?.results || []);
    } catch (e) {
      console.error("Failed to load coupons:", e);
      setError("Failed to load coupons.");
    }
  };

  const handleSave = async () => {
    setError("");
    if (!form.code.trim() || !form.value) {
      setError("Code and discount value are required.");
      return;
    }
    try {
      await createCoupon({
        code: form.code.trim(),
        value: Number(form.value),
      });
      setForm({ code: "", value: "" });
      load();
    } catch (e) {
      console.error("Create coupon failed:", e);
      setError(e?.response?.data?.detail || "Failed to create coupon.");
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm("Delete this coupon?")) return;
    try {
      await deleteCoupon(id);
      load();
    } catch (e) {
      console.error("Delete coupon failed:", e);
      setError("Failed to delete coupon.");
    }
  };

  return (
    <div className="page">
      <h2>Coupons</h2>
      {error && <p style={{ color: "red" }}>{error}</p>}
      <div className="card" style={{ marginTop: 20 }}>
        <input
          placeholder="Code"
          value={form.code}
          onChange={(e) => setForm({ ...form, code: e.target.value })}
        />
        <input
          placeholder="Discount Value"
          type="number"
          value={form.value}
          onChange={(e) => setForm({ ...form, value: e.target.value })}
        />
        <button className="topbar-button" onClick={handleSave}>Add Coupon</button>
      </div>

      <div className="card" style={{ marginTop: 20 }}>
        <table className="table">
          <thead>
            <tr>
              <th>Code</th>
              <th>Discount</th>
              <th>Active</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {list.map((c) => (
              <tr key={c.id}>
                <td>{c.code}</td>
                <td>{c.value}</td>
                <td>{c.active ? "✅" : "❌"}</td>
                <td>
                  <button className="topbar-logout" onClick={() => handleDelete(c.id)}>Delete</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default CouponsPage;
