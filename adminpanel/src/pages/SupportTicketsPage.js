import { useEffect, useState, useCallback } from "react";
import { useNavigate } from "react-router-dom";
import { fetchTickets } from "../api/ticket";

export default function SupportTicketsPage() {
  const [tickets, setTickets] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const navigate = useNavigate();

  const loadTickets = useCallback(async () => {
    try {
      setLoading(true);
      const data = await fetchTickets();
      setTickets((data || []).sort((a, b) => b.id - a.id));
    } catch (err) {
      console.error(err);
      setError("Failed to load tickets");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadTickets();
  }, [loadTickets]);

  if (loading) return <p>Loading tickets...</p>;
  if (error) return <p style={{ color: "red" }}>{error}</p>;

  return (
    <div>
      <h2>Support Tickets</h2>

      {tickets.length === 0 && <p>No tickets found.</p>}

      <div style={{ border: "1px solid #eee" }}>
        {tickets.map((t) => (
          <div
            key={t.id}
            onClick={() => navigate(`/tickets/${t.id}`)}
            style={{
              padding: "12px",
              borderBottom: "1px solid #eee",
              cursor: "pointer",
              display: "flex",
              justifyContent: "space-between",
            }}
          >
            <div>
              <strong>#{t.id}</strong> — {t.subject}
              <div style={{ fontSize: 12, color: "#777" }}>
                {new Date(t.created_at).toLocaleString()}
              </div>
            </div>

            <div>
              <span style={{ marginRight: 8 }}>{t.status}</span>
              <span>{t.priority}</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
