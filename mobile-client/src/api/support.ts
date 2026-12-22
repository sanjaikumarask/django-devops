// src/api/support.ts
import api from "./client";

// Create new ticket
export const createTicket = async (data: {
  subject: string;
  message: string;
  category?: string;
}) => {
  const res = await api.post("/support/tickets/", data);
  return res.data;
};

// Get all tickets for logged-in user
export const getTickets = async () => {
  const res = await api.get("/support/tickets/");
  return res.data;
};

// Get single ticket with messages
export const getTicketDetail = async (id: number | string) => {
  const res = await api.get(`/support/tickets/${id}/`);
  return res.data;
};

// Reply to a ticket
export const replyTicket = async (
  id: number | string,
  message: string
) => {
  const res = await api.post(`/support/tickets/${id}/reply/`, {
    message,
  });
  return res.data;
};
