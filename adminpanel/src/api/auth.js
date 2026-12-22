import apiClient, { setTokens, clearTokens } from "./client";

/**
 * ADMIN LOGIN
 * Calls: POST /api/token/
 */
export const login = async (username, password) => {
  const tokenRes = await apiClient.post("/token/", {
    username,
    password,
  });

  const { access, refresh } = tokenRes.data;
  setTokens(access, refresh);

  // FIXED: Correct backend endpoint: /api/admin/me/
  const meRes = await apiClient.get("/admin/me/");
  return { user: meRes.data, access, refresh };
};

/**
 * GET ADMIN PROFILE
 * FIXED: backend endpoint is /api/admin/me/
 */
export const fetchMe = async () => {
  const res = await apiClient.get("/admin/me/");
  return res.data;
};

export const logoutApi = async () => {
  clearTokens();
};
