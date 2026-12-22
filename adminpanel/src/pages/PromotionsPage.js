import React, { useEffect, useState } from "react";
import { fetchPromotions, createPromotion, deletePromotion } from "../api/marketing";

const PromotionsPage = () => {
  const [list, setList] = useState([]);
  const [form, setForm] = useState({
    title: "",
    subtitle: "",
    banner_type: "HOME_CAROUSEL",
    image: null,
  });
  const [error, setError] = useState("");

  useEffect(() => { load(); }, []);

  const load = async () => {
    try {
      const data = await fetchPromotions();
      setList(Array.isArray(data) ? data : data?.results || []);
    } catch (e) {
      console.error("Failed to load promotions:", e);
      setError("Failed to load promotions.");
    }
  };

  const handleSave = async () => {
    setError("");
    if (!form.title.trim()) {
      setError("Title is required.");
      return;
    }
    try {
      const fd = new FormData();
      fd.append("title", form.title.trim());
      if (form.subtitle.trim()) fd.append("subtitle", form.subtitle.trim());
      fd.append("banner_type", form.banner_type);
      if (form.image) fd.append("image", form.image);
      await createPromotion(fd);
      setForm({ title: "", subtitle: "", banner_type: "HOME_CAROUSEL", image: null });
      load();
    } catch (e) {
      console.error("Create promotion failed:", e);
      setError(e?.response?.data?.detail || "Failed to create promotion (image is required).");
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm("Delete this promotion?")) return;
    try {
      await deletePromotion(id);
      load();
    } catch (e) {
      console.error("Delete promotion failed:", e);
      setError("Failed to delete promotion.");
    }
  };

  return (
    <div className="page">
      <h2>Promotions</h2>
      {error && <p style={{ color: "red" }}>{error}</p>}
      <div className="card" style={{ marginTop: 20 }}>
        <input
          placeholder="Title"
          value={form.title}
          onChange={(e) => setForm({ ...form, title: e.target.value })}
        />
        <input
          placeholder="Subtitle"
          value={form.subtitle}
          onChange={(e) => setForm({ ...form, subtitle: e.target.value })}
        />
        <select
          value={form.banner_type}
          onChange={(e) => setForm({ ...form, banner_type: e.target.value })}
        >
          <option value="HOME_CAROUSEL">Home Carousel</option>
          <option value="TRENDING">Trending</option>
          <option value="OFFER_BANNER">Offer Banner</option>
        </select>
        <input
          type="file"
          accept="image/*"
          onChange={(e) => setForm({ ...form, image: e.target.files?.[0] || null })}
        />
        <button className="topbar-button" onClick={handleSave}>Add Promotion</button>
      </div>

      <div className="card" style={{ marginTop: 20 }}>
        <table className="table">
          <thead>
            <tr>
              <th>Title</th>
              <th>Type</th>
              <th>Active</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {list.map((p) => (
              <tr key={p.id}>
                <td>{p.title}</td>
                <td>{p.banner_type}</td>
                <td>{p.is_active ? "✅" : "❌"}</td>
                <td>
                  <button className="topbar-logout" onClick={() => handleDelete(p.id)}>Delete</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default PromotionsPage;
