import React from "react";
import { Link } from "react-router-dom";
import { useCart } from "../context/CartContext";
import fallbackImage from "../assets/products/fallback.jpg";
import "./ProductCard.css";

/* =========================
   IMAGE RESOLVER (SAFE)
========================= */
function resolveImage(img) {
  if (!img) return fallbackImage;

  // Only force http in local dev
  if (import.meta.env.DEV) {
    return img.replace(/^https:\/\//, "http://");
  }

  return img;
}

const ProductCard = ({ product }) => {
  const { addToCart } = useCart();

  const available = Number(product.available_stock ?? 0);
  const isOutOfStock = available <= 0;

  const handleAdd = async (e) => {
    e.preventDefault();
    e.stopPropagation();

    if (isOutOfStock) return;

    try {
      await addToCart(product.id, 1);
    } catch (err) {
      console.error("Add to cart failed:", err);
    }
  };

  const imageSrc = resolveImage(product.image_url || product.image);

  const CardWrapper = isOutOfStock ? "div" : Link;
  const cardProps = isOutOfStock
    ? {}
    : { to: `/products/${product.id}` };

  return (
    <div className={`product-card ${isOutOfStock ? "out" : ""}`}>
      <CardWrapper {...cardProps}>
        <div className="product-image-wrap">
          <img
            src={imageSrc}
            alt={product.name}
            className="product-image"
            loading="lazy"
            onError={(e) => {
              e.currentTarget.src = fallbackImage;
            }}
          />
        </div>

        <div className="product-info">
          <h3>{product.name}</h3>

          <p className="category">
            {product.category?.name || "—"}
          </p>

          <p className="price">₹{product.price}</p>

          <p className={`stock ${isOutOfStock ? "red" : "green"}`}>
            {isOutOfStock
              ? "Out of stock"
              : `In stock: ${available}`}
          </p>
        </div>
      </CardWrapper>

      <button
        onClick={handleAdd}
        className="add-btn"
        disabled={isOutOfStock}
      >
        {isOutOfStock ? "Out of Stock" : "Add to Cart"}
      </button>
    </div>
  );
};

export default ProductCard;
