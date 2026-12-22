import axios from "axios";
import AsyncStorage from "@react-native-async-storage/async-storage";

const BASE_URL = "http://192.169.1.137/api/";


const ACCESS_KEY = "access_token";
const REFRESH_KEY = "refresh_token";

const api = axios.create({
  baseURL: BASE_URL,
  timeout: 15000,
});

// ✅ Attach token + log requests
api.interceptors.request.use(
  async (config) => {
    const url = config.url || "";

    // Don't attach token when requesting new tokens
    if (!url.includes("/token/")) {
      const token = await AsyncStorage.getItem(ACCESS_KEY);

      console.log(
        "➡️ API",
        config.method?.toUpperCase(),
        url,
        "TOKEN?",
        token ? "YES" : "NO"
      );

      if (token) {
        config.headers.Authorization = `Bearer ${token}`;
      }
    } else {
      console.log("➡️ API", config.method?.toUpperCase(), url, "(no auth)");
    }

    return config;
  },
  (error) => Promise.reject(error)
);

// ✅ Handle 401 globally
api.interceptors.response.use(
  (res) => res,
  async (error) => {
    const status = error.response?.status;
    const url = error.config?.url;

    if (status === 401) {
      console.log("⛔ 401 from", url, "→ clearing tokens");
      await AsyncStorage.removeItem(ACCESS_KEY);
      await AsyncStorage.removeItem(REFRESH_KEY);
    }

    return Promise.reject(error);
  }
);

export default api;

// 🔐 Save tokens
export const setTokens = async (access: string, refresh: string) => {
  await AsyncStorage.setItem(ACCESS_KEY, access);
  await AsyncStorage.setItem(REFRESH_KEY, refresh);
};

// 🧹 Clear tokens
export const clearTokens = async () => {
  await AsyncStorage.removeItem(ACCESS_KEY);
  await AsyncStorage.removeItem(REFRESH_KEY);
};
