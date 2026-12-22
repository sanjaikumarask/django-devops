# Vendor Panel Application

Source:
- frontend/src/vendor/
- frontend/src/vendor/pages/
- frontend/src/vendor/services/

This application is used by **vendors only**.

---

## Responsibilities
- View assigned VendorOrders
- Update VendorOrder status
- Manage own products
- View earnings (read-only)

Vendors **cannot**:
- Modify customer orders directly
- Modify ledger entries
- Access other vendors’ data

---

## Pages (Mapped to Code)

| Page | File |
|----|----|
| Login | vendor/pages/Login.jsx |
| Dashboard | vendor/pages/Dashboard.jsx |
| Orders | vendor/pages/Orders.jsx |
| Products | vendor/pages/Products.jsx |
| Product Create | vendor/pages/ProductCreate.jsx |
| Product Edit | vendor/pages/ProductEdit.jsx |
| Earnings | vendor/pages/Earnings.jsx |

---

## API Services

Located in:
- vendor/services/api.js
- vendor/services/vendorApi.js
- vendor/services/auth.js

---

## Vendor Auth
Backend:
- POST /api/accounts/vendor/login/

Frontend:
- vendor/pages/Login.jsx
- vendor/services/auth.js

---

## Vendor Order APIs
Backend:
- GET /api/orders/vendor/
- GET /api/orders/vendor/{vendor_order_id}/
- POST /api/orders/vendor/{vendor_order_id}/status/

Frontend:
- vendor/pages/Orders.jsx

Rules:
- Strict state machine
- No skipping states
- Backend validates transitions

---

## Vendor Product APIs
Backend:
- GET /api/products/vendor/
- POST /api/products/vendor/
- PUT /api/products/vendor/{id}/

Frontend:
- vendor/pages/Products.jsx
- vendor/pages/ProductCreate.jsx
- vendor/pages/ProductEdit.jsx

Rule:
- Vendor can only manage own products

---

## Vendor Earnings APIs
Backend:
- GET /api/ledger/vendor/

Frontend:
- vendor/pages/Earnings.jsx

Rule:
- Read-only
- Ledger is immutable

---

## Security Rules
- Vendor frontend never calls customer endpoints
- Vendor frontend never calls admin endpoints
- Vendor identity is always enforced server-side
