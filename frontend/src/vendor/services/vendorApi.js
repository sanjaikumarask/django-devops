import axios from "axios";

/* ================= BASE CLIENT ================= */

const apiClient = axios.create({
  baseURL: "/api/",
  timeout: 15000,
});

/* ================= VENDOR PANEL CLIENT ================= */

const vendorApi = axios.create({
  baseURL: "/api/vendor/panel/",
  timeout: 15000,
});

/* ================= AUTH ================= */

function attachVendorAuth(config) {
  const token = localStorage.getItem("vendor_access_token");

  if (token) {
    config.headers = {
      ...config.headers,
      Authorization: `Bearer ${token}`,
    };
  }

  return config;
}

vendorApi.interceptors.request.use(attachVendorAuth);
apiClient.interceptors.request.use(attachVendorAuth);

/* ================= RESPONSE ================= */

async function handleAuthError(error) {
  const original = error?.config;
  if (error?.response?.status === 401 && original && !original._retry) {
    original._retry = true;
    const refresh = localStorage.getItem("vendor_refresh_token");
    if (refresh) {
      try {
        const res = await axios.post("/api/token/refresh/", { refresh });
        const newAccess = res.data?.access;
        if (newAccess) {
          localStorage.setItem("vendor_access_token", newAccess);
          original.headers = {
            ...original.headers,
            Authorization: `Bearer ${newAccess}`,
          };
          return axios(original);
        }
      } catch {
        // fall through to clear & redirect
      }
    }
    localStorage.removeItem("vendor_access_token");
    localStorage.removeItem("vendor_refresh_token");
    window.location.replace("/vendor/login");
  }

  return Promise.reject(error);
}

vendorApi.interceptors.response.use(
  response => response,
  handleAuthError
);

apiClient.interceptors.response.use(
  response => response,
  handleAuthError
);

/* ================= DASHBOARD ================= */

export const getVendorDashboard = async (range = "7d") => {
  const { data } = await vendorApi.get("dashboard/", {
    params: { range },
  });

  return {
    kpis: data?.kpis ?? {},
    alerts: Array.isArray(data?.alerts) ? data.alerts : [],
    charts: {
      sales: Array.isArray(data?.charts?.sales)
        ? data.charts.sales
        : [],
    },
    needs_action_orders: Array.isArray(data?.needs_action_orders)
      ? data.needs_action_orders
      : [],
    top_products: Array.isArray(data?.top_products)
      ? data.top_products
      : [],
  };
};

/* ================= PRODUCTS ================= */

export const getVendorProducts = async () => {
  const { data } = await vendorApi.get("products/");
  return Array.isArray(data) ? data : data?.results || [];
};

export const getVendorProduct = async (id) => {
  const { data } = await vendorApi.get(`products/${id}/`);
  return data ?? null;
};

export const createVendorProduct = async (formData) => {
  const { data } = await vendorApi.post("products/", formData);
  return data;
};

export const updateVendorProduct = async (id, payload) => {
  const { data } = await vendorApi.patch(`products/${id}/`, payload);
  return data;
};

export const disableVendorProduct = async (id) => {
  const { data } = await vendorApi.patch(`products/${id}/`, {
    is_active: false,
  });
  return data;
};

/* ================= ORDERS ================= */

export const getVendorOrders = async () => {
  const { data } = await vendorApi.get("orders/");
  return Array.isArray(data) ? data : data?.results || [];
};

/**
 * 🔥 CRITICAL FIX
 * Status updates DO NOT belong to vendor panel API
 * They belong to orders service
 */
export const updateVendorOrderStatus = async (orderId, status) => {
  const { data } = await apiClient.patch(
    `vendor/orders/orders/${orderId}/status/`,
    { status }
  );
  return data;
};

/* ================= INVENTORY ================= */

export const updateVendorInventory = async (productId, totalStock) => {
  const { data } = await apiClient.patch(
    `inventory/vendor/products/${productId}/inventory/`,
    { total_stock: totalStock }
  );
  return data;
};

/* ================= EARNINGS ================= */

export const getVendorEarnings = async () => {
  const { data } = await apiClient.get("ledger/vendor/earnings/");
  return data ?? {};
};

export default vendorApi;
