# Customer Web Application

Source:
- frontend/
- frontend/src/pages/
- frontend/src/services/
- frontend/src/utils/axios.js

This application is the **customer-facing storefront**.

---

## Responsibilities
- Browse products
- Manage cart
- Place orders
- Make payments
- View order history
- Leave reviews

The customer frontend has **zero authority** over:
- Order status changes
- Inventory
- Payments after initiation

---

## Pages (Mapped to Code)

| Page | File |
|----|----|
| Home | pages/HomePage.jsx |
| Products | pages/ProductsPage.jsx |
| Product Detail | pages/ProductDetailPage.jsx |
| Cart | pages/CartPage.jsx |
| Checkout | pages/CheckoutPage.jsx |
| Order Confirmation | pages/OrderConfirmationPage.jsx |
| Login / OAuth | pages/LoginPage.jsx |
| OAuth Callback | pages/OAuthCallback.jsx |

---

## API Services

Located in:
- src/services/
- src/utils/axios.js

### Auth APIs
Backend:
- POST /api/accounts/oauth/google/
- POST /api/accounts/oauth/facebook/

Frontend files:
- services/auth.js
- pages/LoginPage.jsx

Notes:
- JWT stored client-side
- Backend validates identity and role

---

### Product APIs
Backend:
- GET /api/products/
- GET /api/products/{id}/

Frontend:
- HomePage.jsx
- ProductsPage.jsx
- ProductDetailPage.jsx

Service:
- services/api.js

---

### Cart APIs
Backend:
- GET /api/cart/
- POST /api/cart/add/
- POST /api/cart/remove/

Frontend:
- CartPage.jsx
- ProductDetailPage.jsx

Rules:
- Cart is session-scoped
- Cart is ephemeral

---

### Order APIs
Backend:
- POST /api/orders/create/
- GET /api/orders/me/

Frontend:
- CheckoutPage.jsx
- OrderConfirmationPage.jsx

Side Effects:
- Inventory reserved
- VendorOrders created

---

### Payment APIs
Backend:
- POST /api/payments/create/
- POST /api/payments/verify/

Frontend:
- CheckoutPage.jsx

Notes:
- Frontend only initiates payment
- Backend verifies and finalizes

---

### Review APIs
Backend:
- POST /api/reviews/

Frontend:
- ProductDetailPage.jsx

Rule:
- Only allowed for DELIVERED orders

---

## Security Rules (Non-Negotiable)
- Customer frontend never calls vendor endpoints
- Customer frontend never touches admin APIs
- Backend enforces ownership on every request
