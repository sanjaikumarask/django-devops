# 📱 Mobile App: Integration Blueprint

This document provides a technical map for connecting your React Native Mobile Frontend to the Multivendor Backend.

---

## 🔗 Master Endpoint Implementation Map

Use this table to wire your UI components to the correct backend services.

### **🛍️ 1. Shopping & Discovery**
| UI Screen / Action | Backend Endpoint | Method | Key Data Required |
| :--- | :--- | :--- | :--- |
| **Home Screen** (Banner/Lists) | `/products/` | `GET` | None |
| **Category Drawer/Filters** | `/categories/` | `GET` | None |
| **Product Detail Page** | `/products/<id>/` | `GET` | Product ID / SKU |
| **Reviews Section** | `/reviews/products/<id>/reviews/` | `GET` | Product ID |

### **🛒 2. Cart Management**
*Critical: All cart calls must include the `X-Guest-Id` header (automatically handled by our client).*

| UI Screen / Action | Backend Endpoint | Method | Key Data Required |
| :--- | :--- | :--- | :--- |
| **View Cart Page** | `/cart/` | `GET` | None |
| **"Add to Cart" Button** | `/cart/add/` | `POST` | `product_id`, `qty` |
| **Increase/Decrease Qty** | `/cart/update/` | `POST` | `product_id`, `qty` |
| **Remove Item** | `/cart/remove/` | `POST` | `product_id` |

### **🔐 3. Authentication & Profile**
| UI Screen / Action | Backend Endpoint | Method | Key Data Required |
| :--- | :--- | :--- | :--- |
| **Login Button** | `/token/` | `POST` | `username`, `password` |
| **Token Refresh** (Background) | `/token/refresh/` | `POST` | `refresh_token` |
| **Profile Page** | `/accounts/me/` | `GET` | Access Token |
| **Social Login (Google)** | `/accounts/google/` | `GET` | Redirect URL |

### **💳 4. Checkout & Payments**
| UI Screen / Action | Backend Endpoint | Method | Key Data Required |
| :--- | :--- | :--- | :--- |
| **"Place Order" Click** | `/orders/create/` | `POST` | Address, Payment Method |
| **Initiate Razorpay** | `/payments/create-order/` | `POST` | Order ID |
| **Verify Payment** | `/payments/verify/` | `POST` | `razorpay_payment_id`, `signature` |

### **📦 5. Post-Purchase & Support**
| UI Screen / Action | Backend Endpoint | Method | Key Data Required |
| :--- | :--- | :--- | :--- |
| **Order History** (Guest) | `/orders/guest/` | `GET` | None (Uses Guest ID) |
| **Order History** (Login) | `/orders/me/` | `GET` | Access Token |
| **Live Order Tracking** | `/orders/<id>/tracking/` | `GET` | Order ID |
| **Submit Feedback** | `/reviews/` | `POST` | `rating`, `comment` |
| **Create Ticket** | `/support/tickets/` | `POST` | `subject`, `message` |

---

## 🛠️ Connection Setup Steps

To ensure a stable and production-ready connection, implement these steps in order.

### Step 1: Set up the Client
In `src/api/client.ts`, configure your Axios instance.
*   **Base URL**: `http://localhost/api/` (Use `10.0.2.2` for Android).
*   **Persistence**: Attach the `X-Guest-Id` to every request.
*   **Authorization**: Inject the `Bearer <token>` for all authenticated calls.

### Step 2: Implement the 401 State Machine
The app must automatically watch for **HTTP 401** (Unauthorized) responses.
1.  **Detect**: Catch 401 in an axios response interceptor.
2.  **Retry**: Call `/token/refresh/` to get a new access token.
3.  **Fallback**: If refresh fails, clear `AsyncStorage` and redirect the user back to the **Login Screen**.

### Step 3: Add Real-time Updates
Connect to the WebSocket: `ws://localhost/ws/notifications/`.
This provides instant push notifications for:
*   Order being Shipped.
*   Order Delivered.
*   Admin alerts.
*   This removes the need for expensive API polling.
