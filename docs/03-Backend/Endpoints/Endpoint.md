

## 🔐 AUTH / ACCOUNTS (`accounts`)

| Method | Endpoint |
|------|---------|
| POST | `/api/accounts/oauth/google/` |
| POST | `/api/accounts/oauth/facebook/` |
| POST | `/api/accounts/oauth/` |
| POST | `/api/accounts/vendor/login/` |
| POST | `/api/accounts/token/refresh/` |

---

## 🛒 CART (`cart`)

| Method | Endpoint |
|------|---------|
| GET | `/api/cart/` |
| POST | `/api/cart/add/` |
| POST | `/api/cart/remove/` |
| POST | `/api/cart/clear/` |

---

## 📦 PRODUCTS (`products`)

### Public
| Method | Endpoint |
|------|---------|
| GET | `/api/products/` |
| GET | `/api/products/{id}/` |

### Vendor
| Method | Endpoint |
|------|---------|
| GET | `/api/products/vendor/` |
| POST | `/api/products/vendor/` |
| PUT | `/api/products/vendor/{id}/` |
| DELETE | `/api/products/vendor/{id}/` |

---

## 📦 INVENTORY (`inventory`)

| Method | Endpoint |
|------|---------|
| POST | `/api/inventory/reserve/` |
| POST | `/api/inventory/release/` |
| GET | `/api/inventory/vendor/` |

---

## 🧾 ORDERS (`orders`)

### Customer
| Method | Endpoint |
|------|---------|
| POST | `/api/orders/create/` |
| GET | `/api/orders/me/` |
| GET | `/api/orders/{id}/` |
| GET | `/api/orders/guest/{id}/` |

### Vendor
| Method | Endpoint |
|------|---------|
| GET | `/api/orders/vendor/` |
| GET | `/api/orders/vendor/{id}/` |
| POST | `/api/orders/vendor/{id}/status/` |
| GET | `/api/orders/vendor/analytics/` |

### Admin
| Method | Endpoint |
|------|---------|
| POST | `/api/admin/orders/{id}/override/` |

---

## 💳 PAYMENTS (`payments`)

| Method | Endpoint |
|------|---------|
| POST | `/api/payments/create/` |
| POST | `/api/payments/verify/` |
| POST | `/api/payments/webhook/` |

---

## 📊 LEDGER / BILLING (`ledger`, `billing`)

| Method | Endpoint |
|------|---------|
| GET | `/api/ledger/vendor/` |
| GET | `/api/ledger/admin/` |
| GET | `/api/billing/payouts/` |

---

## 🚚 SHIPPING (`shipping`)

| Method | Endpoint |
|------|---------|
| POST | `/api/shipping/create/` |
| GET | `/api/shipping/{order_id}/` |
| POST | `/api/shipping/webhook/` |

---

## ⭐ REVIEWS (`reviews`)

| Method | Endpoint |
|------|---------|
| POST | `/api/reviews/` |
| GET | `/api/reviews/product/{id}/` |

---

## 🔔 NOTIFICATIONS (`notifications`)

| Method | Endpoint |
|------|---------|
| GET | `/api/notifications/` |
| POST | `/api/notifications/read/` |

---

## 🛠 ADMIN PANEL API (`adminpanel_api`)

| Method | Endpoint |
|------|---------|
| GET | `/api/admin/vendors/` |
| GET | `/api/admin/orders/` |
| GET | `/api/admin/support/` |
| GET | `/api/admin/analytics/` |

---

#


