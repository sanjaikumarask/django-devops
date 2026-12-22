import { useEffect, useState } from "react";
import {
  getVendors,
  approveVendor,
  rejectVendor,
} from "../api/vendors";
import "../styles.css";

export default function VendorsPage() {
  const [vendors, setVendors] = useState([]);
  const [loading, setLoading] = useState(true);
  const [actionLoading, setActionLoading] = useState(null);
  const [error, setError] = useState("");

  const loadVendors = async () => {
    try {
      setLoading(true);
      setError("");

      const res = await getVendors();
      const data = Array.isArray(res) ? res : res?.results || [];
      setVendors(data);
    } catch (err) {
      console.error("Load vendors failed:", err);
      setError("Failed to load vendors");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadVendors();
  }, []);

  const handleApprove = async (id) => {
    if (!window.confirm("Approve this vendor and make it live?")) return;
    try {
      setActionLoading(id);
      await approveVendor(id);
      await loadVendors();
    } catch {
      alert("Failed to approve vendor");
    } finally {
      setActionLoading(null);
    }
  };

  const handleReject = async (id) => {
    if (!window.confirm("Reject this vendor? This cannot be undone.")) return;
    try {
      setActionLoading(id);
      await rejectVendor(id);
      await loadVendors();
    } catch {
      alert("Failed to reject vendor");
    } finally {
      setActionLoading(null);
    }
  };

  if (loading) return <div>Loading vendors…</div>;
  if (error) return <div style={{ color: "red" }}>{error}</div>;

  return (
    <div className="page">
      <h1 className="page-title">Vendors</h1>

      <div className="panel">
        <table className="table">
          <thead>
            <tr>
              <th>Vendor</th>
              <th>Owner</th>
              <th>Status</th>
              <th>Account</th>
              <th style={{ width: 220 }}>Actions</th>
            </tr>
          </thead>

          <tbody>
            {vendors.map((v) => {
              const status = v.is_rejected
                ? "REJECTED"
                : v.is_approved
                ? "APPROVED"
                : "PENDING";

              return (
                <tr
                  key={v.id}
                  className={v.is_rejected ? "row-muted" : ""}
                >
                  {/* Vendor Identity */}
                  <td>
                    <strong>{v.name}</strong>
                    <div className="text-muted">
                      Vendor ID #{v.id}
                    </div>
                  </td>

                  {/* Owner */}
                  <td>{v.owner_email || "—"}</td>

                  {/* Approval Status */}
                  <td>
                    <span
                      className={`badge badge-${status.toLowerCase()}`}
                    >
                      {status}
                    </span>
                  </td>

                  {/* Live / Disabled */}
                  <td>
                    {v.is_active ? (
                      <span className="badge badge-live">
                        LIVE
                      </span>
                    ) : (
                      <span className="badge badge-muted">
                        DISABLED
                      </span>
                    )}
                  </td>

                  {/* Actions */}
                  <td>
                    {!v.is_approved && !v.is_rejected ? (
                      <>
                        <button
                          className="btn btn-primary"
                          disabled={actionLoading === v.id}
                          onClick={() =>
                            handleApprove(v.id)
                          }
                        >
                          Approve
                        </button>

                        <button
                          className="btn btn-danger"
                          disabled={actionLoading === v.id}
                          onClick={() =>
                            handleReject(v.id)
                          }
                          style={{ marginLeft: 8 }}
                        >
                          Reject
                        </button>
                      </>
                    ) : (
                      <span className="text-muted">
                        No actions
                      </span>
                    )}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>

        {vendors.length === 0 && (
          <div style={{ padding: 16 }}>
            No vendors found
          </div>
        )}
      </div>
    </div>
  );
}
