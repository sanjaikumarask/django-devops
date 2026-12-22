import axios from "axios";

const instance = axios.create({
  baseURL: "/",
  withCredentials: true,
});

// Attach token if you use JWT
instance.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem("access_token");
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

export default instance;
