// src/services/adminApi.js
import apiClient from "./client";

/* ===================== DASHBOARD ===================== */

export function fetchDashboardSummary() {
  return apiClient.get("/admin/dashboard/").then(res => res.data);
}

export function fetchSystemStats() {
  return apiClient.get("/admin/system-stats/").then(res => res.data);
}

/* ===================== ORDERS ===================== */

export function fetchOrders(params = {}) {
  return apiClient.get("/admin/orders/", { params }).then(res => res.data);
}

export function fetchOrderDetail(id) {
  return apiClient.get(`/admin/orders/${id}/`).then(res => res.data);
}

/* ===================== CUSTOMERS ===================== */

export function fetchCustomers(params = {}) {
  return apiClient.get("/admin/customers/", { params }).then(res => res.data);
}

/* ===================== 🔥 VENDORS (MISSING PART) ===================== */

export function fetchVendors() {
  return apiClient.get("/admin/vendors/").then(res => res.data);
}

export function approveVendor(id) {
  return apiClient.post(`/admin/vendors/${id}/approve/`);
}

export function rejectVendor(id) {
  return apiClient.post(`/admin/vendors/${id}/reject/`);
}
