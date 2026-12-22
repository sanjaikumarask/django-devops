import { useEffect, useState, useCallback } from "react";
import { fetchTicket, replyTicket, updateTicketStatus } from "../api/ticket";
import { useParams, useNavigate } from "react-router-dom";

// Must match backend VALID_TRANSITIONS
const TRANSITIONS = {
  OPEN: ["IN_PROGRESS", "WAITING"],
  IN_PROGRESS: ["WAITING", "RESOLVED"],
  WAITING: ["IN_PROGRESS", "RESOLVED"],
  RESOLVED: ["CLOSED"],
  CLOSED: [],
};

export default function TicketDetailPage() {
  const { id } = useParams();
  const navigate = useNavigate();

  const [ticket, setTicket] = useState(null);
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(true);
  const [sending, setSending] = useState(false);
  const [updating, setUpdating] = useState(false);
  const [error, setError] = useState("");

  const loadTicket = useCallback(async () => {
    try {
      setLoading(true);
      const data = await fetchTicket(id);
      setTicket(data);
      setError("");
    } catch (err) {
      console.error("Load ticket failed", err);
      setError("Failed to load ticket");
    } finally {
      setLoading(false);
    }
  }, [id]);

  useEffect(() => {
    loadTicket();
  }, [loadTicket]);

  const sendReply = async () => {
    if (!message.trim()) return;

    try {
      setSending(true);
      await replyTicket(id, message.trim());
      setMessage("");
      await loadTicket();
    } catch (err) {
      console.error("Reply failed", err);
      alert("Failed to send reply");
    } finally {
      setSending(false);
    }
  };

  const changeStatus = async (newStatus) => {
    try {
      setUpdating(true);
      await updateTicketStatus(id, newStatus);
      await loadTicket();
    } catch (err) {
      console.error("Status update failed", err);
      alert(
        err?.response?.data?.detail ||
          `Failed to change status to ${newStatus}`
      );
    } finally {
      setUpdating(false);
    }
  };

  if (loading) return <p>Loading...</p>;
  if (error) return <p style={{ color: "red" }}>{error}</p>;
  if (!ticket) return null;

  const allowed = TRANSITIONS[ticket.status] || [];

  return (
    <div>
      <button onClick={() => navigate("/tickets")}>← Back</button>

      <h2>
        #{ticket.id} — {ticket.subject}
      </h2>

      <p>
        <strong>Status:</strong> {ticket.status} |{" "}
        <strong>Priority:</strong> {ticket.priority}
      </p>

      {/* ✅ Status Actions */}
      <div style={{ marginBottom: 10 }}>
        {allowed.length === 0 && (
          <p style={{ color: "#777" }}>No further actions allowed.</p>
        )}

        {allowed.map((s) => (
          <button
            key={s}
            onClick={() => changeStatus(s)}
            disabled={updating}
            style={{ marginRight: 8 }}
          >
            {updating ? "Updating..." : `Mark ${s}`}
          </button>
        ))}
      </div>

      <hr />

      <h4>Conversation</h4>
      {(ticket.messages || []).length === 0 && <p>No messages yet.</p>}

      {(ticket.messages || []).map((m) => (
        <div
          key={m.id}
          style={{
            marginBottom: 10,
            padding: 8,
            background: m.sender === "admin" ? "#eef" : "#f9f9f9",
            border: "1px solid #ddd",
          }}
        >
          <strong>{m.sender}</strong>{" "}
          <small>{new Date(m.created_at).toLocaleString()}</small>
          <div>{m.message}</div>
        </div>
      ))}

      <hr />

      {/* ✅ Reply only if not CLOSED */}
      {ticket.status !== "CLOSED" ? (
        <>
          <textarea
            rows={4}
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            style={{ width: "100%" }}
            placeholder="Type reply..."
          />

          <button onClick={sendReply} disabled={sending}>
            {sending ? "Sending..." : "Send Reply"}
          </button>
        </>
      ) : (
        <p style={{ color: "#777" }}>
          Ticket is closed. No further replies allowed.
        </p>
      )}
    </div>
  );
}
