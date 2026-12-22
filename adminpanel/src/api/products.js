import apiClient from "./client";

// GET all products (admin endpoint — includes inactive & unapproved)
export const fetchProducts = async () => {
  const res = await apiClient.get("/admin/products/");
  return res.data;
};

// GET single product
export const fetchProduct = async (id) => {
  const res = await apiClient.get(`/admin/products/${id}/`);
  return res.data;
};

// CREATE product
export const createProduct = async (data) => {
  const form = new FormData();
  Object.entries(data).forEach(([k, v]) => {
    if (v !== null && v !== undefined && v !== "") {
      form.append(k, v);
    }
  });

  const res = await apiClient.post("/admin/products/", form, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return res.data;
};

// UPDATE product
export const updateProduct = async (id, data) => {
  const form = new FormData();
  Object.entries(data).forEach(([k, v]) => {
    if (v !== null && v !== undefined && v !== "") {
      form.append(k, v);
    }
  });

  const res = await apiClient.patch(`/admin/products/${id}/`, form, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return res.data;
};

// DELETE product
export const deleteProduct = async (id) => {
  const res = await apiClient.delete(`/admin/products/${id}/`);
  return res.data;
};

// CATEGORIES
export const fetchCategories = async () => {
  const res = await apiClient.get("/admin/categories/");
  return res.data;
};

export const createCategory = async (data) => {
  const res = await apiClient.post("/admin/categories/", data);
  return res.data;
};

export const updateCategory = async (id, data) => {
  const res = await apiClient.put(`/admin/categories/${id}/`, data);
  return res.data;
};

export const deleteCategory = async (id) => {
  const res = await apiClient.delete(`/admin/categories/${id}/`);
  return res.data;
};
