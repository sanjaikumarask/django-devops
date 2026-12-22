import apiClient from "./client";

// List inventory items
export const fetchInventoryItems = async (params = {}) => {
  const res = await apiClient.get("inventory/items/", { params });
  return res.data;
};

// Adjust stock (ADMIN ONLY)
export const updateInventoryItem = async (id, payload) => {
  const res = await apiClient.patch(
    `inventory/items/${id}/adjust-stock/`,
    payload
  );
  return res.data;
};

// Inventory logs
export const fetchInventoryLogs = async (params = {}) => {
  const res = await apiClient.get("inventory/logs/", { params });
  return res.data;
};
