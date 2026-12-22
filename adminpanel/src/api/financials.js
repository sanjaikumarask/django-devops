import apiClient from "./client";

export const fetchInvoices = async () => {
  const { data } = await apiClient.get("/admin/invoices/");
  return data.results || data;
};

export const fetchPayments = async () => {
  const { data } = await apiClient.get("/admin/payments/");
  return data.results || data;
};

export const fetchRefunds = async () => {
  const { data } = await apiClient.get("/admin/refunds/");
  return data.results || data;
};

export const markRefundSuccess = async (id) => {
  const { data } = await apiClient.post(`/admin/refunds/${id}/mark_success/`);
  return data;
};

export const markRefundFailed = async (id) => {
  const { data } = await apiClient.post(`/admin/refunds/${id}/mark_failed/`);
  return data;
};
