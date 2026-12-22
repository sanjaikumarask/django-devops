import api from "./client";

export const createPaymentOrder = async (orderId: number) => {
  const res = await api.post("payments/create-order/", {
    order_id: orderId,
  });
  return res.data;
};

// Backend expects: order_id, razorpay_payment_id, razorpay_signature
export const verifyPayment = async (payload: {
  order_id: number;
  razorpay_payment_id: string;
  razorpay_signature: string;
}) => {
  const res = await api.post("payments/verify/", payload);
  return res.data;
};
