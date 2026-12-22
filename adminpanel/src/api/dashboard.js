import apiClient from "./client";

export const fetchDashboardData = async () => {
  const res = await apiClient.get("/admin/dashboard/");
  return res.data;
};

export const fetchSystemStats = async () => {
  const res = await apiClient.get("/admin/system-stats/");
  return res.data;
};
