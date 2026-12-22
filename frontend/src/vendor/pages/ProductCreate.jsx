import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { createVendorProduct } from "../services/vendorApi";
import { getCategories } from "../../services/categoryApi";

export default function ProductCreate() {
  const navigate = useNavigate();

  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [form, setForm] = useState({
    sku: "",
    name: "",
    price: "",
    description: "",
    category: "",
    image: null,
  });

  // =========================
  // LOAD CATEGORIES
  // =========================
  useEffect(() => {
    async function loadCategories() {
      try {
        const data = await getCategories();
        setCategories(Array.isArray(data) ? data : data?.results || []);
      } catch (err) {
        console.error(err);
        setError("Failed to load categories");
      }
    }
    loadCategories();
  }, []);

  // =========================
  // HANDLE INPUT
  // =========================
  function handleChange(e) {
    const { name, value, files } = e.target;
    setForm((prev) => ({
      ...prev,
      [name]: files ? files[0] : value,
    }));
  }

  // =========================
  // SUBMIT
  // =========================
  async function submit(e) {
    e.preventDefault();
    setError("");

    if (!form.sku.trim()) {
      setError("SKU is required");
      return;
    }

    if (!form.name.trim()) {
      setError("Product name is required");
      return;
    }

    if (!form.price || Number(form.price) <= 0) {
      setError("Valid price is required");
      return;
    }

    if (!form.category) {
      setError("Category is required");
      return;
    }

    setLoading(true);

    try {
      const data = new FormData();
      data.append("sku", form.sku.trim());
      data.append("name", form.name.trim());
      data.append("price", form.price); // ✅ string, backend parses
      data.append("category", form.category);

      if (form.description?.trim()) {
        data.append("description", form.description.trim());
      }

      if (form.image) {
        data.append("image", form.image);
      }

      await createVendorProduct(data);

      navigate("/vendor/products");
    } catch (err) {
      console.error(err);
      const msg =
        err?.response?.data
          ? JSON.stringify(err.response.data)
          : "Failed to create product";
      setError(msg);
    } finally {
      setLoading(false);
    }
  }

  // =========================
  // UI
  // =========================
  return (
    <form onSubmit={submit}>
      <h2>Add Product</h2>

      {error && <p style={{ color: "red" }}>{error}</p>}

      <p style={{ color: "#555", fontSize: 13 }}>
        ℹ️ Stock is managed separately. New products start with <b>0 stock</b>.
      </p>

      <input
        name="sku"
        placeholder="SKU (unique)"
        value={form.sku}
        onChange={handleChange}
        required
      />

      <input
        name="name"
        placeholder="Product name"
        value={form.name}
        onChange={handleChange}
        required
      />

      <input
        name="price"
        type="number"
        step="0.01"
        placeholder="Price"
        value={form.price}
        onChange={handleChange}
        required
      />

      <select
        name="category"
        value={form.category}
        onChange={handleChange}
        required
      >
        <option value="">Select category</option>
        {categories.map((c) => (
          <option key={c.id} value={c.id}>
            {c.name}
          </option>
        ))}
      </select>

      <textarea
        name="description"
        placeholder="Description"
        value={form.description}
        onChange={handleChange}
      />

      <input
        name="image"
        type="file"
        accept="image/*"
        onChange={handleChange}
      />

      <button type="submit" disabled={loading}>
        {loading ? "Creating..." : "Create"}
      </button>
    </form>
  );
}
