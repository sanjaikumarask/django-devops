import client from "./client";

// Get approved reviews for a product
export const getProductReviews = async (productId: number) => {
  const res = await client.get(
    `/reviews/products/${productId}/reviews/`
  );
  return res.data;
};

// Create a new review
export const createReview = async (data: {
  product: number;
  order_id: number;
  rating: number;
  comment: string;
}) => {
  const res = await client.post("/reviews/", data);
  return res.data;
};

// My reviews
export const getMyReviews = async () => {
  const res = await client.get("/reviews/my/");
  return res.data;
};
