import React, { useEffect, useState } from "react";
import {
  createProduct,
  updateProduct,
  fetchProduct,
} from "../api/products";
import { fetchCategories } from "../api/categories";
import { useNavigate, useParams } from "react-router-dom";

export default function ProductFormPage() {
  const navigate = useNavigate();
  const { id } = useParams();
  const isEdit = Boolean(id);

  const [categories, setCategories] = useState([]);
  const [form, setForm] = useState({
    sku: "",
    name: "",
    slug: "",
    description: "",
    price: "",
    category: "",
    image: null,
    is_active: true,
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    const loadCats = async () => {
      try {
        const data = await fetchCategories();
        setCategories(Array.isArray(data) ? data : data.results || []);
      } catch (e) {
        console.error("Load categories failed:", e);
      }
    };
    loadCats();
  }, []);

  useEffect(() => {
    const loadProduct = async () => {
      if (!isEdit) return;
      try {
        const data = await fetchProduct(id);
        setForm({
          sku: data.sku || "",
          name: data.name || "",
          slug: data.slug || "",
          description: data.description || "",
          price: data.price || "",
          category:
            typeof data.category === "object"
              ? data.category?.id || ""
              : data.category || "",
          image: null,
          is_active: data.is_active ?? true,
        });
      } catch (e) {
        console.error("Load product failed:", e);
        setError("Failed to load product");
      }
    };
    loadProduct();
  }, [id, isEdit]);

  const handleChange = (e) => {
    const { name, value, type, checked, files } = e.target;
    setForm((prev) => ({
      ...prev,
      [name]:
        type === "checkbox"
          ? checked
          : type === "file"
          ? files[0]
          : value,
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError("");

    try {
      if (isEdit) {
        await updateProduct(id, form);
      } else {
        await createProduct(form);
      }
      navigate("../products");
    } catch (err) {
      console.error("Save product failed:", err);
      setError("Failed to save product.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page">
      <h2>{isEdit ? "Edit Product" : "Add Product"}</h2>

      <form onSubmit={handleSubmit} className="form">
        <input name="sku" placeholder="SKU" value={form.sku} onChange={handleChange} required />
        <input name="name" placeholder="Name" value={form.name} onChange={handleChange} required />
        <input name="slug" placeholder="Slug" value={form.slug} onChange={handleChange} required />
        <textarea name="description" placeholder="Description" value={form.description} onChange={handleChange} />
        <input type="number" name="price" placeholder="Price" value={form.price} onChange={handleChange} required />

        <select name="category" value={form.category} onChange={handleChange} required>
          <option value="">Select category</option>
          {categories.map((c) => (
            <option key={c.id} value={c.id}>{c.name}</option>
          ))}
        </select>

        <input type="file" name="image" onChange={handleChange} />

        <label>
          <input type="checkbox" name="is_active" checked={form.is_active} onChange={handleChange} /> Active
        </label>

        <button type="submit" disabled={loading}>
          {loading ? "Saving…" : isEdit ? "Update Product" : "Save Product"}
        </button>

        {error && <p style={{ color: "red" }}>{error}</p>}
      </form>
    </div>
  );
}
