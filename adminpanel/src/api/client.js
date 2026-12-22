// src/api/client.js
import axios from "axios";

/**
 * API BASE URL
 * Uses env if provided
 * Fallback → same origin + /api (nginx gateway)
 */
const API_BASE =
  process.env.REACT_APP_API_URL ||
  (typeof window !== "undefined"
    ? `${window.location.origin.replace(/\/+$/, "")}/api`
    : "/api");

const apiClient = axios.create({
  baseURL: API_BASE,
  timeout: 30000, // ⏱ increased to prevent admin/product timeouts
  withCredentials: false,
  headers: {
    "Content-Type": "application/json",
  },
});

/* ==============================
   TOKEN STORAGE
============================== */
const ACCESS_KEY = "admin_access_token";
const REFRESH_KEY = "admin_refresh_token";

export const getAccessToken = () => localStorage.getItem(ACCESS_KEY);
export const getRefreshToken = () => localStorage.getItem(REFRESH_KEY);

export const setTokens = (access, refresh) => {
  if (access) localStorage.setItem(ACCESS_KEY, access);
  if (refresh) localStorage.setItem(REFRESH_KEY, refresh);
};

export const clearTokens = () => {
  localStorage.removeItem(ACCESS_KEY);
  localStorage.removeItem(REFRESH_KEY);
};

/* ==============================
   REQUEST INTERCEPTOR
============================== */
apiClient.interceptors.request.use(
  (config) => {
    const token = getAccessToken();
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

/* ==============================
   RESPONSE INTERCEPTOR
   - refresh on 401
   - NO forced redirects
============================== */
apiClient.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config;

    const url = original?.url || "";
    const isAuthRequest = url.includes("/token/") || url.includes("/auth/login/");

    if (error.response?.status === 401 && !original._retry && !isAuthRequest) {
      original._retry = true;

      const refresh = getRefreshToken();
      if (!refresh) {
        clearTokens();
        if (typeof window !== "undefined") window.location.href = "/dashboard/login";
        return Promise.reject(error);
      }
      
      try {
        const res = await axios.post(
          `${API_BASE}/token/refresh/`,
          { refresh },
          { headers: { "Content-Type": "application/json" } }
        );

        const newAccess = res.data.access;
        setTokens(newAccess, refresh);

        original.headers.Authorization = `Bearer ${newAccess}`;
        return apiClient(original);
      } catch (err) {
        clearTokens();
        if (typeof window !== "undefined") window.location.href = "/dashboard/login";
        return Promise.reject(err);
      }
    }

    return Promise.reject(error);
  }
);

export default apiClient;
