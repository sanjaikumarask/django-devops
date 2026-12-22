import { useEffect, useState } from "react";
import { getProducts } from "../services/api";
import fallbackImg from "../assets/products/fallback.jpg";

export default function ProductList() {
  const [products, setProducts] = useState([]);

  useEffect(() => {
    getProducts().then((res) => setProducts(res.data));
  }, []);

  return (
    <div className="products">
      {products.map((product) => {
        const imageUrl = product.image_url || fallbackImg;

        return (
          <div key={product.id} className="product-card">
            <img
              src={imageUrl}
              alt={product.name}
              onError={(e) => (e.target.src = fallbackImg)}
            />
            <h3>{product.name}</h3>
            <p>₹{product.price}</p>
            <p>{product.category?.name}</p>
          </div>
        );
      })}
    </div>
  );
}
