import apiClient from "./client";

// Admin categories
export const fetchCategories = async () => {
  const res = await apiClient.get("/admin/categories/");
  return res.data;
};

export const createCategory = async (data) => {
  const res = await apiClient.post("/admin/categories/", data);
  return res.data;
};
