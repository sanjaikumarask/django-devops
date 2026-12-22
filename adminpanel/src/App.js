import React from "react";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";

import LoginPage from "./pages/LoginPage";
import DashboardPage from "./pages/DashboardPage";
import OrdersPage from "./pages/OrdersPage";
import ProductsPage from "./pages/ProductsPage";
import ProductFormPage from "./pages/ProductFormPage";
import Inventory from "./pages/Inventory";
import InventoryLogs from "./pages/InventoryLogs";
import CustomersPage from "./pages/CustomersPage";
import SupportTicketsPage from "./pages/SupportTicketsPage";
import TicketDetailPage from "./pages/TicketDetailPage";
import ReviewsPage from "./pages/ReviewsPage";
import AnalyticsPage from "./pages/AnalyticsPage";
import VendorsPage from "./pages/VendorsPage";
import PayoutsPendingPage from "./pages/PayoutsPendingPage";
import CategoriesPage from "./pages/CategoriesPage";
import CouponsPage from "./pages/CouponsPage";
import PromotionsPage from "./pages/PromotionsPage";

import InvoicesPage from "./pages/InvoicesPage";
import PaymentsPage from "./pages/PaymentsPage";
import RefundsPage from "./pages/RefundsPage";

import ProtectedRoute from "./components/ProtectedRoute";
import AdminLayout from "./layout/AdminLayout";
import { AuthProvider } from "./context/AuthContext";

const App = () => {
  return (
    <AuthProvider>
      <BrowserRouter basename="/dashboard">
        <Routes>
          {/* ================= AUTH ================= */}
          <Route path="login" element={<LoginPage />} />

          {/* ================= ADMIN ================= */}
          <Route
            path="/"
            element={
              <ProtectedRoute>
                <AdminLayout />
              </ProtectedRoute>
            }
          >
            <Route index element={<Navigate to="dashboard" replace />} />

            <Route path="dashboard" element={<DashboardPage />} />
            <Route path="orders" element={<OrdersPage />} />

            <Route path="products" element={<ProductsPage />} />
            <Route path="products/add" element={<ProductFormPage />} />
            <Route path="products/:id/edit" element={<ProductFormPage />} />

            <Route path="inventory" element={<Inventory />} />
            <Route path="inventory-logs" element={<InventoryLogs />} />

            <Route path="customers" element={<CustomersPage />} />

            <Route path="tickets" element={<SupportTicketsPage />} />
            <Route path="tickets/:id" element={<TicketDetailPage />} />

            <Route path="reviews" element={<ReviewsPage />} />
            <Route path="analytics" element={<AnalyticsPage />} />

            {/* ✅ FIXED ROUTES (NO LEADING SLASH) */}
            <Route path="vendors" element={<VendorsPage />} />
            <Route path="categories" element={<CategoriesPage />} />
            <Route path="coupons" element={<CouponsPage />} />
            <Route path="promotions" element={<PromotionsPage />} />
            <Route path="payouts/pending" element={<PayoutsPendingPage />} />
            <Route path="invoices" element={<InvoicesPage />} />
            <Route path="payments" element={<PaymentsPage />} />
            <Route path="refunds" element={<RefundsPage />} />
          </Route>

          {/* ================= FALLBACK ================= */}
          <Route path="*" element={<Navigate to="login" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
};

export default App;
