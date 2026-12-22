import api from "./client";
import { getGuestId } from "../utils/guest";

export async function getOrders() {
  const guest_id = await getGuestId();
  const res = await api.get("/orders/guest/", {
    params: { guest_id },
  });
  return res.data;
}

export async function getOrderById(orderId: string) {
  const guest_id = await getGuestId();
  const res = await api.get(`/orders/guest/${orderId}/`, {
    params: { guest_id },
  });
  return res.data;
}
