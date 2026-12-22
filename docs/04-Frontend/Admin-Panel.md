# Admin Panel Application

Source:
- adminpanel/
- adminpanel/src/pages/
- adminpanel/src/api/

This application is for **internal administration only**.

---

## Responsibilities
- Global system visibility
- Manual overrides
- Vendor management
- Payout monitoring
- Support ticket handling

Admins have **full read access** and **controlled write access**.

---

## Pages (Mapped to Code)

| Page | File |
|----|----|
| Login | pages/LoginPage.js |
| Dashboard | pages/DashboardPage.js |
| Orders | pages/OrdersPage.js |
| Products | pages/ProductsPage.js |
| Vendors | pages/VendorsPage.js |
| Customers | pages/CustomersPage.js |
| Payouts | pages/PayoutsPendingPage.js |
| Reviews | pages/ReviewsPage.js |
| Support Tickets | pages/SupportTicketsPage.js |
| Analytics | pages/AnalyticsPage.js |

---

## API Layer

Located in:
- adminpanel/src/api/

Examples:
- orders.js
- vendors.js
- analytics.js
- payments.js
- support.js

---

## Admin Order APIs
Backend:
- GET /api/admin/orders/
- POST /api/admin/orders/{order_id}/override/

Rules:
- Override reason required
- Actions logged
- No silent mutations

---

## Vendor Management APIs
Backend:
- GET /api/admin/vendors/
- PUT /api/admin/vendors/{id}/

---

## Financial APIs
Backend:
- GET /api/ledger/admin/
- GET /api/billing/payouts/

Rule:
- Ledger is source of truth
- Admins cannot edit ledger entries

---

## Security Rules
- Admin actions are audited
- Admin tokens must never be exposed
- Admin frontend is not public
