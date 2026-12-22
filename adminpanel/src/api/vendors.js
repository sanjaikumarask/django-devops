// adminpanel/src/api/vendors.js
import apiClient from "./client";

export const getVendors = () =>
  apiClient.get("/admin/vendors/").then(res => res.data);

export const approveVendor = (vendorId) =>
  apiClient.post(`/admin/vendors/${vendorId}/approve/`);

export const rejectVendor = (vendorId) =>
  apiClient.post(`/admin/vendors/${vendorId}/reject/`);
