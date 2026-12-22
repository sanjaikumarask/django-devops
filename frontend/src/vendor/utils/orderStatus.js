// src/vendor/utils/orderStatus.js

export const STATUS_FLOW = {
  PLACED: ["ACCEPTED"],
  ACCEPTED: ["PACKED"],
  PACKED: [],
  SHIPPED: [],
  DELIVERED: [],
  CANCELLED: [],
};

export const STATUS_LABELS = {
  PLACED: "Placed",
  ACCEPTED: "Accepted",
  PACKED: "Packed",
  SHIPPED: "Shipped",
  DELIVERED: "Delivered",
  CANCELLED: "Cancelled",
};
