import apiClient from "./client";

export const fetchPromotions = async () => {
  const res = await apiClient.get("/admin/promotions/");
  return res.data;
};

export const createPromotion = async (data) => {
  const res = await apiClient.post("/admin/promotions/", data);
  return res.data;
};

export const deletePromotion = async (id) => {
  const res = await apiClient.delete(`/admin/promotions/${id}/`);
  return res.data;
};

export const fetchCoupons = async () => {
  const res = await apiClient.get("/admin/coupons/");
  return res.data;
};

export const createCoupon = async (data) => {
  const res = await apiClient.post("/admin/coupons/", data);
  return res.data;
};

export const deleteCoupon = async (id) => {
  const res = await apiClient.delete(`/admin/coupons/${id}/`);
  return res.data;
};
