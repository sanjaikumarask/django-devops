import apiClient from "./client";

const BASE = "/support/admin/tickets";

// List tickets
export const fetchTickets = async (params = {}) => {
  const res = await apiClient.get(`${BASE}/`, { params });
  return res.data;
};

// Get single ticket
export const fetchTicket = async (id) => {
  const res = await apiClient.get(`${BASE}/${id}/`);
  return res.data;
};

// Reply to ticket
export const replyTicket = async (id, message) => {
  if (!message || !message.trim()) {
    throw new Error("Message cannot be empty");
  }

  const res = await apiClient.post(`${BASE}/${id}/reply/`, {
    message: message.trim(),
  });
  return res.data;
};

// Update status
export const updateTicketStatus = async (id, status) => {
  const res = await apiClient.patch(
    `${BASE}/${id}/update_status/`,
    { status }
  );
  return res.data;
};
