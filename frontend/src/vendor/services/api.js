import axios from "axios";

const api = axios.create({
  baseURL: "/api",
});

/* ============================
   CUSTOMER AUTH ONLY
============================ */
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("access_token"); // CUSTOMER ONLY

  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }

  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // CUSTOMER logout only
      localStorage.removeItem("access_token");
      localStorage.removeItem("refresh_token");
    }
    return Promise.reject(error);
  }
);

export default api;
