import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { fetchProducts, deleteProduct } from "../api/products";
import "../styles.css";

export default function ProductsPage() {
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const navigate = useNavigate();

  const load = async () => {
    setLoading(true);
    setError("");
    try {
      const data = await fetchProducts();
      const list = Array.isArray(data)
        ? data
        : Array.isArray(data?.results)
        ? data.results
        : [];
      setProducts(list);
    } catch (e) {
      console.error("Load products failed:", e);
      setError("Failed to load products.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const handleDelete = async (id) => {
    if (!window.confirm("Delete this product?")) return;
    try {
      await deleteProduct(id);
      setProducts((prev) => prev.filter((p) => p.id !== id));
    } catch (e) {
      console.error("Delete failed:", e);
      alert("Failed to delete product");
    }
  };

  if (loading) return <p>Loading products…</p>;
  if (error) return <p style={{ color: "red" }}>{error}</p>;

  return (
    <div className="page products-page">
      <div className="page-header">
        <h2>Products</h2>
        <button className="btn-primary" onClick={() => navigate("add")}>
          + Add Product
        </button>
      </div>

      <table className="table">
        <thead>
          <tr>
            <th>ID</th>
            <th>Image</th>
            <th>Name</th>
            <th>Price</th>
            <th>Category</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          {products.map((p) => (
            <tr key={p.id}>
              <td>{p.id}</td>
              <td>
                {p.image_url || p.image ? (
                  <img
                    src={p.image_url || p.image}
                    alt={p.name}
                    style={{ width: 50, height: 50, objectFit: "cover" }}
                  />
                ) : (
                  "—"
                )}
              </td>
              <td>{p.name}</td>
              <td>₹ {p.price}</td>
              <td>{p.category_name || p.category?.name || "—"}</td>
              <td>
                <button
                  className="btn-sm"
                  onClick={() => navigate(`${p.id}/edit`)}
                >
                  Edit
                </button>
                <button
                  className="btn-sm danger"
                  onClick={() => handleDelete(p.id)}
                >
                  Delete
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
