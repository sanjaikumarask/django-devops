// src/pages/ReviewsPage.js
import { useEffect, useState, useContext } from "react";
import { getPendingReviews, approveReview } from "../api/reviews";
import { AuthContext } from "../context/AuthContext";

export default function ReviewsPage() {
  const { user } = useContext(AuthContext);

  const [reviews, setReviews] = useState([]);
  const [loading, setLoading] = useState(true);
  const [actionId, setActionId] = useState(null);
  const [error, setError] = useState("");

  const loadReviews = async () => {
    try {
      setLoading(true);
      setError("");
      const data = await getPendingReviews();
      console.log("PENDING REVIEWS →", data);
      setReviews(data.results || data);
    } catch (err) {
      console.error("Load reviews failed FULL:", err?.response || err);
      const msg =
        err?.response?.data?.detail ||
        err?.response?.data?.message ||
        "Failed to load pending reviews";
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (user) {
      loadReviews();
    }
  }, [user]);

  const handleApprove = async (id) => {
    if (!window.confirm("Approve this review?")) return;
    try {
      setActionId(id);
      await approveReview(id);
      await loadReviews();
    } catch (err) {
      console.error("Approve failed FULL:", err?.response || err);
      alert(
        err?.response?.data?.detail ||
          err?.response?.data?.message ||
          "Approve failed"
      );
    } finally {
      setActionId(null);
    }
  };

  if (!user) return <p>Please login.</p>;
  if (loading) return <p>Loading reviews...</p>;
  if (error) return <p style={{ color: "red" }}>{error}</p>;

  return (
    <div style={{ padding: 20 }}>
      <h2>Pending Reviews</h2>

      {reviews.length === 0 ? (
        <p>No pending reviews 🎉</p>
      ) : (
        <table border="1" cellPadding="8" cellSpacing="0" width="100%">
          <thead>
            <tr>
              <th>User</th>
              <th>Product</th>
              <th>Order</th>
              <th>Rating</th>
              <th>Comment</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            {reviews.map((r) => (
              <tr key={r.id}>
                <td>{r.user}</td>
                <td>{r.product}</td>
                <td>{r.order}</td>
                <td>{r.rating}</td>
                <td>{r.comment}</td>
                <td>
                  <button
                    onClick={() => handleApprove(r.id)}
                    disabled={actionId === r.id}
                  >
                    {actionId === r.id ? "Approving..." : "Approve"}
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
