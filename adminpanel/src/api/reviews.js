// src/api/reviews.js
import client from "./client";

// GET pending reviews
export const getPendingReviews = async () => {
  const res = await client.get("/reviews/admin/reviews/pending/");
  return res.data;
};

// APPROVE review (UpdateAPIView → PATCH)
export const approveReview = async (id) => {
  const res = await client.patch(
    `/reviews/admin/reviews/${id}/approve/`,
    { is_approved: true }
  );
  return res.data;
};
