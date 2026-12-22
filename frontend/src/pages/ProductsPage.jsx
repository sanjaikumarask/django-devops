import React, { useState, useEffect, useMemo } from "react";
import { useSearchParams } from "react-router-dom";
import { getProducts, getCategories } from "../services/api";
import ProductCard from "../components/ProductCard";
import "../styles/ProductsPage.css";

const PAGE_SIZE = 12;

export default function ProductsPage() {
  const [products, setProducts] = useState([]);
  const [categories, setCategories] = useState([]);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [searchTerm, setSearchTerm] = useState("");
  const [sortOption, setSortOption] = useState("");
  const [page, setPage] = useState(1);

  const [searchParams, setSearchParams] = useSearchParams();
  const selectedCategory = searchParams.get("category") || "";

  /* =========================
     LOAD DATA
  ============================ */
  useEffect(() => {
    async function load() {
      try {
        const p = await getProducts();
        const c = await getCategories();

        const list = Array.isArray(p) ? p : p?.results || [];

        setProducts(list);
        setCategories(Array.isArray(c) ? c : c?.results || []);
      } catch (err) {
        console.error("Products load failed:", err);
        setProducts([]);
        setCategories([]);
        setError("Failed to load products.");
      } finally {
        setLoading(false);
      }
    }

    load();
  }, []);

  /* ✅ RESET PAGE WHEN CATEGORY CHANGES */
  useEffect(() => {
    setPage(1);
  }, [selectedCategory]);

  /* =========================
     RESOLVE SELECTED CATEGORY → ID
  ============================ */
  const selectedCategoryId = useMemo(() => {
    if (!selectedCategory) return null;
    const sc = selectedCategory.toLowerCase();

    const match = categories.find(
      (c) =>
        (c.slug && c.slug.toLowerCase() === sc) ||
        (c.name && c.name.toLowerCase() === sc) ||
        String(c.id) === selectedCategory
    );

    return match ? match.id : null;
  }, [categories, selectedCategory]);

  /* =========================
     FILTERING + SEARCH + SORT
  ============================ */
  const filteredProducts = useMemo(() => {
    let list = [...products];

    // SEARCH
    if (searchTerm.trim()) {
      const term = searchTerm.toLowerCase();
      list = list.filter(
        (p) =>
          p?.name?.toLowerCase().includes(term) ||
          p?.description?.toLowerCase().includes(term)
      );
    }

    // ✅ FIXED CATEGORY FILTER (HANDLES ALL SHAPES)
    if (selectedCategory) {
      list = list.filter((p) => {
        const cat = p?.category;
        if (!cat) return false;

        // If product.category is id
        if (typeof cat === "number" || typeof cat === "string") {
          if (selectedCategoryId !== null) {
            return Number(cat) === Number(selectedCategoryId);
          }
          return (
            String(cat).toLowerCase() ===
            selectedCategory.toLowerCase()
          );
        }

        // If product.category is object
        if (selectedCategoryId !== null && cat.id != null) {
          return Number(cat.id) === Number(selectedCategoryId);
        }

        const slug = cat.slug || cat.name;
        return (
          slug &&
          slug.toLowerCase() ===
            selectedCategory.toLowerCase()
        );
      });
    }

    // SORTING
    if (sortOption) {
      const getPrice = (x) => Number(x?.price) || 0;

      switch (sortOption) {
        case "price-low":
          list.sort((a, b) => getPrice(a) - getPrice(b));
          break;
        case "price-high":
          list.sort((a, b) => getPrice(b) - getPrice(a));
          break;
        case "name-asc":
          list.sort((a, b) => a?.name?.localeCompare(b?.name));
          break;
        case "name-desc":
          list.sort((a, b) => b?.name?.localeCompare(a?.name));
          break;
        default:
          break;
      }
    }

    return list;
  }, [products, searchTerm, selectedCategory, selectedCategoryId, sortOption]);

  /* =========================
     PAGINATION
  ============================ */
  const totalPages = Math.ceil(filteredProducts.length / PAGE_SIZE);

  const paginatedProducts = filteredProducts.slice(
    (page - 1) * PAGE_SIZE,
    page * PAGE_SIZE
  );

  const resetPage = () => setPage(1);

  const handleCategoryChange = (value) => {
    resetPage();
    if (value) setSearchParams({ category: value });
    else setSearchParams({});
  };

  /* =========================
     RENDERING
  ============================ */
  if (loading) return <div className="products-loading">Loading products…</div>;
  if (error) return <div className="products-error">{error}</div>;

  return (
    <div className="products-page">
      <div className="products-header">
        <div>
          <h1>Shop Products</h1>
          <p>Browse our complete collection</p>
        </div>

        <div className="filters">
          <input
            type="text"
            placeholder="Search products…"
            value={searchTerm}
            onChange={(e) => {
              setSearchTerm(e.target.value);
              resetPage();
            }}
            className="search-input"
          />

          <select
            value={selectedCategory}
            onChange={(e) => handleCategoryChange(e.target.value)}
            className="category-select"
          >
            <option value="">All Categories</option>
            {categories.map((c) => (
              <option
                key={c.id}
                value={c.slug || c.name || String(c.id)}
              >
                {c.name}
              </option>
            ))}
          </select>

          <select
            value={sortOption}
            onChange={(e) => {
              setSortOption(e.target.value);
              resetPage();
            }}
            className="sort-select"
          >
            <option value="">Sort By</option>
            <option value="price-low">Price: Low → High</option>
            <option value="price-high">Price: High → Low</option>
            <option value="name-asc">Name: A → Z</option>
            <option value="name-desc">Name: Z → A</option>
          </select>
        </div>
      </div>

      {paginatedProducts.length === 0 ? (
        <div className="no-products">
          <h2>No products found</h2>
        </div>
      ) : (
        <>
          <div className="products-grid">
            {paginatedProducts.map((product) => (
              <ProductCard key={product.id} product={product} />
            ))}
          </div>

          {totalPages > 1 && (
            <div className="pagination">
              <button
                disabled={page === 1}
                onClick={() => setPage((p) => p - 1)}
              >
                Prev
              </button>
              <span>
                Page {page} of {totalPages}
              </span>
              <button
                disabled={page === totalPages}
                onClick={() => setPage((p) => p + 1)}
              >
                Next
              </button>
            </div>
          )}
        </>
      )}
    </div>
  );
}

