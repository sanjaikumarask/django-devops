import api from "./client";
import { getGuestId } from "../utils/guest";

export const addToCart = async (productId: number, qty: number = 1) => {
  const guest_id = await getGuestId();
  const res = await api.post("cart/add/", {
    guest_id,
    product_id: productId,
    qty,
  });
  return res.data;
};

export const updateCartItem = async (sku: string, qty: number) => {
  const guest_id = await getGuestId();
  const res = await api.post("cart/update/", {
    guest_id,
    sku,
    qty,
  });
  return res.data;
};

export const removeFromCart = async (sku: string) => {
  const guest_id = await getGuestId();
  const res = await api.post("cart/remove/", {
    guest_id,
    sku,
  });
  return res.data;
};

export const getCart = async () => {
  const guest_id = await getGuestId();
  const res = await api.get("cart/", { params: { guest_id } });
  return res.data;
};
