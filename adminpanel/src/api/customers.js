import apiClient from "./client";

// CUSTOMERS
export const fetchCustomers = async (params = {}) => {
  const res = await apiClient.get("/admin/customers/", { params });
  return res.data;
};

export const fetchCustomer = async (id) => {
  const res = await apiClient.get(`/admin/customers/${id}/`);
  return res.data;
};

// CUSTOMER ORDERS (filtered admin orders)
export const fetchCustomerOrders = async (customerId) => {
  const res = await apiClient.get("/admin/orders/", {
    params: { customer_id: customerId },
  });
  return res.data;
};
