import { Navigate, Outlet } from "react-router-dom";
import VendorSidebar from "./VendorSidebar";
import VendorTopbar from "./VendorTopbar";

export default function VendorLayout() {
  const token = localStorage.getItem("vendor_access_token");
  if (!token) {
    return <Navigate to="/vendor/login" replace />;
  }

  return (
    <div className="flex min-h-screen bg-gray-50">
      {/* SIDEBAR */}
      <VendorSidebar />

      {/* CONTENT */}
      <div className="flex-1 flex flex-col">
        <VendorTopbar />

        <main className="flex-1 overflow-y-auto">
          <div className="max-w-7xl mx-auto px-6 py-6">
            <Outlet />
          </div>
        </main>
      </div>
    </div>
  );
}
