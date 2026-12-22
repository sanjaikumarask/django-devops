// src/api/support.js
import apiClient from "./client";

// Get all tickets (admin)
export const getAdminTickets = async (params = {}) => {
  const res = await apiClient.get("/support/admin/tickets/", { params });
  return res.data;
};

// Get single ticket with messages (admin)
export const getAdminTicket = async (id) => {
  const res = await apiClient.get(`/support/admin/tickets/${id}/`);
  return res.data;
};

// Reply to a ticket (admin)
export const replyToTicket = async (id, message) => {
  const res = await apiClient.post(
    `/support/admin/tickets/${id}/reply/`,
    { message }
  );
  return res.data;
};

// Update ticket status (admin)
export const updateTicketStatus = async (id, status) => {
  const res = await apiClient.patch(
    `/support/admin/tickets/${id}/update_status/`,
    { status }
  );
  return res.data;
};
