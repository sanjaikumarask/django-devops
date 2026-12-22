import React from "react";
import { Routes, Route, Navigate } from "react-router-dom";
import { useAuth } from "./context/AuthContext";

/* ================= CUSTOMER ================= */
import Header from "./components/Header";
import Footer from "./components/Footer";

import HomePage from "./pages/HomePage";
import ProductsPage from "./pages/ProductsPage";
import ProductDetailPage from "./pages/ProductDetailPage";
import CartPage from "./pages/CartPage";
import CheckoutPage from "./pages/CheckoutPage";
import OrderConfirmationPage from "./pages/OrderConfirmationPage";
import LoginPage from "./pages/LoginPage";
import OAuthCallback from "./pages/OAuthCallback";

/* ================= VENDOR ================= */
import VendorLayout from "./vendor/layout/VendorLayout";
import VendorLogin from "./vendor/pages/Login";
import VendorDashboard from "./vendor/pages/Dashboard";
import VendorOrders from "./vendor/pages/Orders";
import VendorProducts from "./vendor/pages/Products";
import VendorProductCreate from "./vendor/pages/ProductCreate";
import VendorProductEdit from "./vendor/pages/ProductEdit";
import VendorEarnings from "./vendor/pages/Earnings"; // 🔑 NEW

/* ================= CUSTOMER PROTECTION ================= */
function CustomerProtectedRoute({ children }) {
  const { user, ready } = useAuth();
  if (!ready) return null;
  return user ? children : <Navigate to="/login" replace />;
}

/* ================= CUSTOMER LAYOUT ================= */
function CustomerLayout({ children }) {
  return (
    <>
      <Header />
      <main className="main-content">{children}</main>
      <Footer />
    </>
  );
}

/* ================= APP ================= */
export default function App() {
  return (
    <Routes>
      {/* ================= CUSTOMER ================= */}
      <Route
        path="/"
        element={
          <CustomerLayout>
            <HomePage />
          </CustomerLayout>
        }
      />

      <Route
        path="/products"
        element={
          <CustomerLayout>
            <ProductsPage />
          </CustomerLayout>
        }
      />

      <Route
        path="/products/:id"
        element={
          <CustomerLayout>
            <ProductDetailPage />
          </CustomerLayout>
        }
      />

      <Route
        path="/cart"
        element={
          <CustomerLayout>
            <CartPage />
          </CustomerLayout>
        }
      />

      <Route
        path="/checkout"
        element={
          <CustomerProtectedRoute>
            <CustomerLayout>
              <CheckoutPage />
            </CustomerLayout>
          </CustomerProtectedRoute>
        }
      />

      <Route
        path="/order-confirmation/:orderId"
        element={
          <CustomerProtectedRoute>
            <CustomerLayout>
              <OrderConfirmationPage />
            </CustomerLayout>
          </CustomerProtectedRoute>
        }
      />

      <Route
        path="/login"
        element={
          <CustomerLayout>
            <LoginPage />
          </CustomerLayout>
        }
      />

      <Route path="/oauth/callback" element={<OAuthCallback />} />

      {/* ================= VENDOR ================= */}
      <Route path="/vendor/login" element={<VendorLogin />} />

      <Route path="/vendor" element={<VendorLayout />}>
        {/* DEFAULT */}
        <Route index element={<Navigate to="dashboard" replace />} />

        {/* DASHBOARD */}
        <Route path="dashboard" element={<VendorDashboard />} />

        {/* PRODUCTS */}
        <Route path="products" element={<VendorProducts />} />
        <Route path="products/new" element={<VendorProductCreate />} />
        <Route path="products/:id/edit" element={<VendorProductEdit />} />

        {/* ORDERS */}
        <Route path="orders" element={<VendorOrders />} />

        {/* 🔑 EARNINGS */}
        <Route path="earnings" element={<VendorEarnings />} />
      </Route>

      {/* ================= FALLBACK ================= */}
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
