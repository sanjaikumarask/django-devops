import React, { useEffect, useState } from "react";
import { getProducts, getCategories } from "../services/api";
import { Link } from "react-router-dom";
import HomeCarousel from "../components/HomeCarousel";
import ProductCard from "../components/ProductCard";
import "../styles/HomePage.css";

const HomePage = () => {
  const [products, setProducts] = useState(null);
  const [categories, setCategories] = useState([]);
  const [error, setError] = useState(false);

  useEffect(() => {
    const load = async () => {
      try {
        const productData = await getProducts();
        const categoryData = await getCategories();

        const list = Array.isArray(productData)
          ? productData
          : productData?.results || [];

        const catList = Array.isArray(categoryData)
          ? categoryData
          : categoryData?.results || [];

        setProducts(list.slice(0, 8));
        setCategories(catList);
      } catch (err) {
        console.error("Homepage load failed:", err);
        setError(true);
        setProducts([]);
      }
    };

    load();
  }, []);

  if (products === null) {
    return <div className="home-loading">Loading storefront…</div>;
  }

  if (error) {
    return <div className="home-error">Failed to load homepage.</div>;
  }

  return (
    <div className="home-page">
      {/* HERO */}
      <section className="hero">
        <div className="hero-content">
          <h1>Shop Smarter. Live Better.</h1>
          <p>Discover premium products at unbeatable prices</p>
          <Link to="/products" className="hero-btn">
            Shop Now
          </Link>
        </div>
      </section>

      {/* CAROUSEL */}
      <section className="carousel-section">
        <HomeCarousel />
      </section>

      {/* FEATURED PRODUCTS */}
      <section className="featured">
        <div className="section-header">
          <h2>Featured Products</h2>
          <Link to="/products" className="view-all">
            View All
          </Link>
        </div>

        {/* ✅✅✅ THIS IS THE CRITICAL FIX */}
        <div className="home-products-grid">
          {products.length > 0 ? (
            products.map((product) => (
              <ProductCard key={product.id} product={product} />
            ))
          ) : (
            <div className="no-products">No products available</div>
          )}
        </div>
      </section>

      {/* CATEGORIES */}
      <section className="categories">
        <div className="section-header">
          <h2>Shop by Category</h2>
        </div>

        <div className="categories-grid">
          {categories.length > 0 ? (
            categories.map((cat) => (
              <Link
                key={cat.id}
                to={`/products?category=${cat.slug}`}
                className="category-card"
              >
                <h3>{cat.name}</h3>
                <p>Explore collection</p>
              </Link>
            ))
          ) : (
            <div className="no-categories">No categories available</div>
          )}
        </div>
      </section>
    </div>
  );
};

export default HomePage;
