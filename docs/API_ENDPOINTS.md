# 🚀 Multivendor Project: API Master Registry (Notion Ready)

> [!NOTE]
> This is a comprehensive list of all backend API endpoints. You can copy-paste this directly into **Notion** or any other documentation tool.

## 📡 Base System Details
- **Base API URL**: `http://localhost/api`
- **Media URL**: `http://localhost/media`
- **Protocol**: HTTP/WSS (Local Development)

---

## 🔐 1. Authentication & Security
Manage user sessions and security tokens.

| Status | Method | Endpoint | Description |
| :--- | :--- | :--- | :--- |
| ✅ | `POST` | `/api/token/` | Get Access & Refresh tokens |
| ✅ | `POST` | `/api/token/refresh/` | Refresh Access Token |
| 🌐 | `GET` | `/api/auth/oauth/google/redirect/` | Google OAuth Login |
| 🌐 | `GET` | `/api/auth/oauth/facebook/redirect/` | Facebook OAuth Login |
| 🏪 | `POST` | `/api/auth/vendor/login/` | Vendor-specific Login |

---

## 🛒 2. Customer Storefront
Everything needed for the shopping experience (C-End).

### 📦 Catalog & Discovery
| Status | Method | Endpoint | Description |
| :--- | :--- | :--- | :--- |
| ✅ | `GET` | `/api/products/` | List all products |
| ✅ | `GET` | `/api/products/<sku>/` | Product detailed view |
| ✅ | `GET` | `/api/categories/` | Category list |

### 🛍️ Cart Management
*Note: Include `guest_id` in headers/params for non-authed users.*
| Status | Method | Endpoint | Description |
| :--- | :--- | :--- | :--- |
| ✅ | `GET` | `/api/cart/` | View current cart |
| ✅ | `POST` | `/api/cart/add/` | Add item to cart |
| ✅ | `POST` | `/api/cart/update/` | Update item quantity |
| ✅ | `POST` | `/api/cart/remove/` | Remove item |
| ✅ | `POST` | `/api/cart/clear/` | Clear whole cart |

### 🧾 Checkout & Orders
| Status | Method | Endpoint | Description |
| :--- | :--- | :--- | :--- |
| ✅ | `POST` | `/api/orders/create/` | Create a new order |
| ✅ | `GET` | `/api/orders/me/` | User's order history |
| ✅ | `GET` | `/api/orders/guest/` | Guest's order history |
| 🚚 | `GET` | `/api/orders/<id>/tracking/` | Logistic tracking details |

### 💳 Payments
| Status | Method | Endpoint | Description |
| :--- | :--- | :--- | :--- |
| ✅ | `POST` | `/api/payments/create-order/` | Create Razorpay order |
| ✅ | `POST` | `/api/payments/verify/` | Verify payment success |

---

## 🏬 3. Vendor Dashboard
Restricted to active marketplace sellers.

| Status | Method | Endpoint | Description |
| :--- | :--- | :--- | :--- |
| 📊 | `GET` | `/api/vendor/panel/dashboard/` | Sales & Order Overview |
| 📦 | `GET` | `/api/vendor/panel/orders/` | Manage vendor orders |
| 🚀 | `GET` | `/api/vendor/panel/orders/ready-to-ship/` | Fulfillment queue |
| 💰 | `GET` | `/api/ledger/vendor/earnings/` | Earnings breakdown |
| 📉 | `PATCH`| `/api/inventory/vendor/products/<id>/inventory/` | Stock updates |

---

## 🕵️ 4. Admin Management
Super-user access to moderate the entire platform.

| Status | Method | Endpoint | Description |
| :--- | :--- | :--- | :--- |
| 🏢 | `POST` | `/api/admin/vendors/<id>/approve/` | Approve new vendors |
| 🔎 | `POST` | `/api/admin/products/<id>/approve/` | Approve new listings |
| 📈 | `GET` | `/api/analytics/sales-summary/` | Global sales data |
| 🩺 | `GET` | `/api/analytics/system/health/` | Service health status |

---

## 🔔 5. Real-time Notifications
| Type | Protocol | Endpoint | Description |
| :--- | :--- | :--- | :--- |
| ⚡ | `WSS` | `ws://localhost/ws/notifications/` | Real-time order & admin alerts |
