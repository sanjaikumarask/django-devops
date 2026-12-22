import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  getVendorProducts,
  disableVendorProduct,
  updateVendorInventory, // 🔑 CORRECT FUNCTION
} from "../services/vendorApi";

export default function VendorProducts() {
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [updatingId, setUpdatingId] = useState(null);
  const [stockInputs, setStockInputs] = useState({});

  async function loadProducts() {
    setLoading(true);
    try {
      const data = await getVendorProducts();
      setProducts(Array.isArray(data) ? data : []);
    } finally {
      setLoading(false);
    }
  }

  async function disableProduct(id) {
    if (!window.confirm("Disable this product?")) return;

    setUpdatingId(id);
    try {
      await disableVendorProduct(id);
      await loadProducts();
    } catch (e) {
      alert(e?.response?.data?.detail || "Failed to disable product");
    } finally {
      setUpdatingId(null);
    }
  }

  async function updateStock(p) {
    const raw = stockInputs[p.id];
    if (raw === "" || raw === undefined) return;

    const newStock = Number(raw);
    const reserved = Number(p.reserved_stock ?? 0);
    const sold = Number(p.sold_stock ?? 0);
    const minStock = reserved + sold;

    if (!Number.isInteger(newStock) || newStock < 0) {
      alert("Stock must be a non-negative integer");
      return;
    }

    if (newStock < minStock) {
      alert(`Stock cannot be less than ${minStock} (reserved + sold)`);
      return;
    }

    setUpdatingId(p.id);
    try {
      await updateVendorInventory(p.id, newStock); // 🔑 FIXED
      setStockInputs((prev) => ({ ...prev, [p.id]: "" }));
      await loadProducts();
    } catch (e) {
      alert(e?.response?.data?.error || "Failed to update stock");
    } finally {
      setUpdatingId(null);
    }
  }

  useEffect(() => {
    loadProducts();
  }, []);

  if (loading) return <p>Loading products…</p>;

  return (
    <div>
      <h2>My Products</h2>

      <Link to="/vendor/products/new">
        <button>Add Product</button>
      </Link>

      {products.length === 0 && <p>No products yet.</p>}

      {products.map((p) => {
        const total = Number(p.total_stock ?? 0);
        const reserved = Number(p.reserved_stock ?? 0);
        const sold = Number(p.sold_stock ?? 0);
        const available = Number(p.available_stock ?? 0);

        const minStock = reserved + sold;
        const isLowStock = available > 0 && available <= 5;
        const isOutOfStock = available === 0;

        return (
          <div
            key={p.id}
            style={{
              border: "1px solid #ccc",
              padding: 12,
              marginTop: 12,
              opacity: p.is_active === false ? 0.6 : 1,
            }}
          >
            <p><b>{p.name}</b></p>
            <p>₹{p.price}</p>

            <p>
              <b>Inventory</b><br />
              Total: {total}<br />
              Reserved: {reserved}<br />
              Sold: {sold}<br />
              Available:{" "}
              {isOutOfStock ? (
                <span style={{ color: "red" }}>0</span>
              ) : isLowStock ? (
                <span style={{ color: "orange" }}>{available} (Low)</span>
              ) : (
                available
              )}
            </p>

            <div style={{ marginTop: 8 }}>
              <input
                type="number"
                min={minStock}
                placeholder={`Min ${minStock}`}
                value={stockInputs[p.id] ?? ""}
                onChange={(e) =>
                  setStockInputs((prev) => ({
                    ...prev,
                    [p.id]: e.target.value,
                  }))
                }
              />
              <button
                onClick={() => updateStock(p)}
                disabled={updatingId === p.id}
                style={{ marginLeft: 8 }}
              >
                {updatingId === p.id ? "Updating…" : "Update Stock"}
              </button>
            </div>

            <p style={{ marginTop: 8 }}>
              Status:{" "}
              {p.is_active === false ? (
                <span style={{ color: "gray" }}>Disabled</span>
              ) : isOutOfStock ? (
                <span style={{ color: "red" }}>Out of Stock</span>
              ) : (
                <span style={{ color: "green" }}>Active</span>
              )}
            </p>

            <Link to={`/vendor/products/${p.id}/edit`}>
              <button>Edit</button>
            </Link>

            {p.is_active !== false && (
              <button
                onClick={() => disableProduct(p.id)}
                style={{ marginLeft: 8 }}
              >
                Disable
              </button>
            )}
          </div>
        );
      })}
    </div>
  );
}
