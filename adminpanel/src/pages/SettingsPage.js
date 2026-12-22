import React from "react";

const SettingsPage = () => {
  return (
    <div className="page">
      <div className="page-header">
        <h2>Settings</h2>
        <span className="page-subtitle">Store configuration</span>
      </div>

      <div className="card">
        <form className="form-grid">
          <div className="form-group">
            <label>Store Name</label>
            <input type="text" defaultValue="Single Vendor Store" />
          </div>
          <div className="form-group">
            <label>Support Email</label>
            <input type="email" defaultValue="support@example.com" />
          </div>
          <div className="form-group">
            <label>Currency</label>
            <select defaultValue="INR">
              <option value="INR">INR (₹)</option>
              <option value="USD">USD ($)</option>
            </select>
          </div>
          <div className="form-actions">
            <button type="button" className="topbar-button">
              Save Changes
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default SettingsPage;
