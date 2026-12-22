// src/services/api.js
import axios from "axios";

/* =========================
   BASE URL (CRITICAL FIX)
========================= */
// ❌ NEVER end baseURL with a slash
const BASE =
  import.meta.env.VITE_API_BASE_URL || "/api";

/* =========================
   AXIOS INSTANCE
========================= */
const api = axios.create({
  baseURL: BASE,
  timeout: 15000,
  headers: {
    "Content-Type": "application/json",
  },
});

/* =========================
   TOKEN STORAGE
========================= */
const ACCESS_KEY = "access_token";
const REFRESH_KEY = "refresh_token";

export function saveTokens({ access, refresh }) {
  if (access) {
    localStorage.setItem(ACCESS_KEY, access);
    api.defaults.headers.common.Authorization = `Bearer ${access}`;
  }
  if (refresh) {
    localStorage.setItem(REFRESH_KEY, refresh);
  }
}

export function clearTokens() {
  localStorage.removeItem(ACCESS_KEY);
  localStorage.removeItem(REFRESH_KEY);
  delete api.defaults.headers.common.Authorization;
}

export function getAccessToken() {
  return localStorage.getItem(ACCESS_KEY);
}

/* =========================
   REQUEST INTERCEPTOR
========================= */
api.interceptors.request.use(
  (config) => {
    const token = getAccessToken();

    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }

    // 🔍 CLEAN DEBUG LOG
    console.log(
      "API →",
      config.method?.toUpperCase(),
      `${BASE}/${config.url}`
    );

    return config;
  },
  (error) => Promise.reject(error)
);

/* =========================
   RESPONSE INTERCEPTOR
========================= */
api.interceptors.response.use(
  (res) => res,
  (err) => {
    const status = err?.response?.status;

    if (status === 401 || status === 403) {
      clearTokens();
    }

    return Promise.reject(err);
  }
);

/* =========================
   CART API (NO LEADING SLASH)
========================= */
export async function getCart({ guest_id }) {
  return (await api.get("cart/", { params: { guest_id } })).data;
}

export async function addToCart({ guest_id, product_id, qty }) {
  return (await api.post("cart/add/", { guest_id, product_id, qty })).data;
}

export async function updateCartItem({ guest_id, product_id, qty }) {
  return (await api.post("cart/update/", { guest_id, product_id, qty })).data;
}

export async function removeFromCart({ guest_id, product_id }) {
  return (await api.post("cart/remove/", { guest_id, product_id })).data;
}

export async function clearCart({ guest_id }) {
  return (await api.post("cart/clear/", { guest_id })).data;
}

/* =========================
   ORDERS
========================= */
export async function createOrder(payload) {
  return (await api.post("orders/create/", payload)).data;
}

/* =========================
   PRODUCTS
========================= */
export async function getProducts(params = {}) {
  return (await api.get("products/", { params })).data;
}

export async function searchProducts(query) {
  return (await api.get("products/", { params: { search: query } })).data;
}

export async function getProduct(id) {
  return (await api.get(`products/${id}/`)).data;
}

export async function getCategories() {
  return (await api.get("categories/")).data;
}

export default api;
