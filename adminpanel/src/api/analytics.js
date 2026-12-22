// src/api/analytics.js
import apiClient from "./client";
import { fetchOrderMetrics } from "./orders";

export const fetchDashboardSummary = async () => {
  const res = await apiClient.get("/admin/dashboard/");
  return res.data;
};

export const fetchSystemStats = async () => {
  const res = await apiClient.get("/admin/system-stats/");
  return res.data;
};

export const fetchCategorySales = async () => {
  const res = await apiClient.get("/analytics/categories/sales/");
  return res.data;
};

export const fetchCategoryDistribution = async () => {
  const res = await apiClient.get("/analytics/categories/distribution/");
  return res.data;
};

export { fetchOrderMetrics };
