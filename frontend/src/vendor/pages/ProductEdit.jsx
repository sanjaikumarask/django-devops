import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { getVendorProduct, updateVendorProduct } from "../services/vendorApi";

export default function VendorProductEdit() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [form, setForm] = useState({});
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    let mounted = true;
    getVendorProduct(id)
      .then((data) => {
        if (!mounted) return;
        if (!data) setError("Product not found.");
        else setForm(data);
      })
      .catch(() => {
        if (mounted) setError("Failed to load product.");
      })
      .finally(() => {
        if (mounted) setLoading(false);
      });
    return () => { mounted = false; };
  }, [id]);

  function handleChange(e) {
    const { name, value, files } = e.target;
    setForm((prev) => ({ ...prev, [name]: files ? files[0] : value }));
  }

  async function submit(e) {
    e.preventDefault();
    setSaving(true);
    setError("");

    try {
      const data = new FormData();
      ["name", "price", "description", "image", "is_active"].forEach((key) => {
        if (form[key] !== undefined && form[key] !== null) {
          data.append(key, form[key]);
        }
      });

      await updateVendorProduct(id, data);
      navigate("/vendor/products");
    } catch (err) {
      setError(err?.response?.data?.detail || "Failed to update product.");
    } finally {
      setSaving(false);
    }
  }

  if (loading) return <p>Loading…</p>;

  return (
    <form onSubmit={submit}>
      <h2>Edit Product</h2>
      {error && <p style={{ color: "red" }}>{error}</p>}

      <label>
        Name
        <input
          name="name"
          value={form.name || ""}
          onChange={handleChange}
        />
      </label>

      <label>
        Price
        <input
          name="price"
          type="number"
          value={form.price || ""}
          onChange={handleChange}
        />
      </label>

      <label>
        Description
        <textarea
          name="description"
          value={form.description || ""}
          onChange={handleChange}
        />
      </label>

      <label>
        Image
        <input name="image" type="file" onChange={handleChange} />
      </label>

      {/* Stock is read-only */}
      <p>
        <b>Stock (read-only)</b><br />
        Total: {form.total_stock ?? "-"}<br />
        Reserved: {form.reserved_stock ?? "-"}<br />
        Sold: {form.sold_stock ?? "-"}<br />
        Available: {form.available_stock ?? "-"}
      </p>

      <button disabled={saving}>{saving ? "Updating…" : "Update"}</button>
    </form>
  );
}
