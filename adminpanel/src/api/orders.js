import apiClient from "./client";

/* =========================================================
   👮 ADMIN – ORDERS
   ========================================================= */

export const fetchOrders = async (params = {}) => {
  const res = await apiClient.get("/admin/orders/", { params });
  return res.data;
};

export const fetchOrder = async (orderId) => {
  if (!orderId) throw new Error("Order ID is required");

  const res = await apiClient.get(`/admin/orders/${orderId}/`);
  return res.data;
};

/* =========================================================
   🚚 SHIPPING (ADMIN)
   ========================================================= */

export const createShipment = async (vendorOrderId) => {
  if (!vendorOrderId) {
    throw new Error("VendorOrder ID is required");
  }

  const res = await apiClient.post(
    `/admin/vendor-orders/${vendorOrderId}/create-shipment/`
  );

  return res.data;
};

/** 🔥 MISSING API – THIS IS WHY YOU HAD NO SHIP BUTTON */
export const shipShipment = async (shipmentId) => {
  if (!shipmentId) {
    throw new Error("Shipment ID is required");
  }

  const res = await apiClient.post(
    `/admin/shipments/${shipmentId}/ship/`
  );

  return res.data;
};

/* =========================================================
   📊 METRICS
   ========================================================= */

export const fetchOrderMetrics = async () => {
  const res = await apiClient.get("/orders/admin/metrics/");
  return res.data;
};
