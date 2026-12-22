import apiClient, { saveTokens, clearTokens } from "./api";

/**
 * LOGIN (Admin)
 * Backend URL: /api/admin/auth/login/
 */
export const login = async (username, password) => {
  const tokenRes = await apiClient.post("admin/auth/login/", {
    username,
    password,
  });

  const { access, refresh } = tokenRes.data;
  saveTokens({ access, refresh });

  // Now get admin profile
  const meRes = await apiClient.get("admin/me/");
  return { user: meRes.data, access, refresh };
};

/**
 * Fetch logged-in admin
 * Backend URL: /api/admin/me/
 */
export const fetchMe = async () => {
  const res = await apiClient.get("admin/me/");
  return res.data;
};

/**
 * Logout
 */
export const logoutApi = async () => {
  clearTokens();
};
