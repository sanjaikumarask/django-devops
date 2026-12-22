import React from "react";
import { Outlet } from "react-router-dom";
import Sidebar from "./Sidebar";
import Topbar from "./Topbar";

const AdminLayout = () => {
  return (
    <div className="admin-layout">
      <Sidebar />
      <div className="admin-content">
        <Topbar />
        <Outlet />   {/* Renders Dashboard, Orders, etc. */}
      </div>
    </div>
  );
};

export default AdminLayout;
