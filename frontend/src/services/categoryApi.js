import api from "./api";

/**
 * Fetch all product categories
 *
 * Correct endpoint:
 * GET /api/categories/
 *
 * Axios baseURL already includes `/api`
 */
export async function getCategories() {
  const response = await api.get("/categories/");
  return response.data;
}
