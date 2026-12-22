import React, { useEffect, useState } from "react";
import { fetchInvoices } from "../api/financials";

const InvoicesPage = () => {
  const [list, setList] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => { load(); }, []);

  const load = async () => {
    setLoading(true);
    try {
      const data = await fetchInvoices();
      setList(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page">
      <h2>Invoices</h2>

      {loading ? <p>Loading...</p> : (
        <div className="card" style={{ marginTop: 20 }}>
          <table className="table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Order ID</th>
                <th>Invoice Num</th>
                <th>Amount</th>
                <th>Created At</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {list.length === 0 && (
                <tr>
                  <td colSpan="6" style={{ textAlign: 'center', padding: '20px' }}>No invoices found.</td>
                </tr>
              )}
              {list.map(i => (
                <tr key={i.id}>
                  <td>{i.id}</td>
                  <td>#{i.order_id}</td>
                  <td>{i.invoice_id}</td>
                  <td>₹{i.amount}</td>
                  <td>{new Date(i.created_at).toLocaleString()}</td>
                  <td>
                    {i.pdf_file ? (
                      <a href={i.pdf_file} target="_blank" rel="noopener noreferrer" style={{color: '#0070f3', textDecoration: 'underline'}}>
                        View PDF
                      </a>
                    ) : "-"}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};

export default InvoicesPage;
