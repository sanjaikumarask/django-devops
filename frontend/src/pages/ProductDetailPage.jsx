// src/pages/ProductDetailPage.jsx
import React, { useState, useEffect } from "react";
import { useParams } from "react-router-dom";
import { getProduct } from "../services/api";
import { useCart } from "../context/CartContext";
import fallbackImage from "../assets/products/fallback.jpg";
import "../styles/ProductDetailPage.css";

const MINIO_PUBLIC =
  typeof window !== "undefined"
    ? `${window.location.origin}/minio/ecommerce/`
    : "/minio/ecommerce/";

/* =========================
   IMAGE RESOLVER
========================= */
function resolveImage(img) {
  if (!img) return fallbackImage;

  if (img.startsWith("http://") || img.startsWith("https://")) {
    return img.replace("http://minio:9000/ecommerce/", MINIO_PUBLIC);
  }

  return MINIO_PUBLIC + img.replace(/^\/+/, "");
}

const ProductDetailPage = () => {
  const { id } = useParams();
  const { addToCart } = useCart();

  const [product, setProduct] = useState(null);
  const [qty, setQty] = useState(1);
  const [loading, setLoading] = useState(true);
  const [added, setAdded] = useState(false);

  /* =========================
     LOAD PRODUCT
  ========================= */
  useEffect(() => {
    const load = async () => {
      try {
        const data = await getProduct(id);
        setProduct(data);
      } catch (err) {
        console.error("Product load error:", err);
        setProduct(null);
      } finally {
        setLoading(false);
      }
    };

    load();
  }, [id]);

  if (loading) {
    return <div className="product-detail loading">Loading…</div>;
  }

  if (!product) {
    return <div className="product-detail">Product not found</div>;
  }

  /* =========================
     🔥 ONLY SOURCE OF TRUTH
     MULTI-VENDOR SAFE
  ========================= */
  const stock = product.available_stock ?? 0;
  const outOfStock = stock <= 0;

  const imageUrl = resolveImage(product.image_url || product.image);

  /* =========================
     ADD TO CART
  ========================= */
  const handleAdd = async () => {
    if (outOfStock) return;

    const safeQty = Math.min(qty, stock);

    try {
      await addToCart(product.id, safeQty);
      setAdded(true);
      setTimeout(() => setAdded(false), 1500);
    } catch (err) {
      console.error("Add to cart failed:", err);
    }
  };

  const price = new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
  }).format(Number(product.price));

  return (
    <div className="product-detail">
      <div className="product-detail-container">

        {/* IMAGE */}
        <div className="product-image-section">
          <img
            src={imageUrl}
            alt={product.name}
            className="product-image-large"
            onError={(e) => {
              e.currentTarget.src = fallbackImage;
            }}
          />
        </div>

        {/* DETAILS */}
        <div className="product-info-section">
          <h1 className="product-title">{product.name}</h1>
          <p className="product-price">{price}</p>

          <p className="product-category">
            Category: {product.category?.name || "Uncategorized"}
          </p>

          <p className="product-sku">SKU: {product.sku}</p>

          <p className={`product-stock ${outOfStock ? "out" : "in"}`}>
            {outOfStock
              ? "Out of stock"
              : `${stock} available`}
          </p>

          <div className="product-description">
            <h3>Description</h3>
            <p>{product.description || "No description available."}</p>
          </div>

          {/* ACTIONS */}
          <div className="product-actions">
            <div className="quantity-selector">
              <label>Quantity:</label>
              <input
                type="number"
                min="1"
                max={stock}
                disabled={outOfStock}
                value={qty}
                onChange={(e) => {
                  const v = parseInt(e.target.value, 10);
                  if (!v || v < 1) setQty(1);
                  else if (v > stock) setQty(stock);
                  else setQty(v);
                }}
              />
            </div>

            <button
              className="add-to-cart-btn"
              disabled={outOfStock}
              onClick={handleAdd}
            >
              {outOfStock ? "Out of Stock" : "Add to Cart"}
            </button>

            {added && <div className="add-toast">Added to cart ✅</div>}
          </div>
        </div>
      </div>
    </div>
  );
};

export default ProductDetailPage;
