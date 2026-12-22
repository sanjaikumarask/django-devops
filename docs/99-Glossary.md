# Glossary

This glossary defines **project-specific terms** used across backend, frontend, and infrastructure.

If a term appears in code or docs, it **must** be defined here.

---

## Core Business Concepts

**Customer**  
An end user who browses products, places orders, and makes payments.

**Vendor**  
A seller who owns products and fulfills VendorOrders.

**Admin**  
An internal operator with full system visibility and limited override powers.

---

## Order & Commerce

**Cart**  
A temporary, session-scoped collection of products before order creation.

**Order**  
A customer-level purchase containing one or more VendorOrders.

**VendorOrder**  
A vendor-specific slice of an Order.  
Each vendor in an Order gets exactly one VendorOrder.

**Order Item**  
A single product entry inside an Order or VendorOrder.

**Order Status**  
The lifecycle state of an Order (PLACED, CONFIRMED, PAID, COMPLETED, CANCELLED).

**VendorOrder Status**  
The lifecycle state of a VendorOrder (PLACED, ACCEPTED, PACKED, SHIPPED, DELIVERED).

**Order Lifecycle**  
The sequence of state transitions an Order or VendorOrder goes through.

---

## Payments & Money

**Payment Intent**  
A request created to initiate a payment with a payment gateway.

**Payment Capture**  
The confirmation that money has been successfully collected.

**Ledger**  
An append-only financial record representing all money movements.

**Ledger Entry**  
A single immutable record in the ledger (payment, refund, payout).

**Refund**  
A negative ledger entry reversing a previous payment.

**Payout**  
Transfer of funds from platform to vendor.

---

## Inventory & Fulfillment

**Inventory**  
Stock quantity available for a product.

**Inventory Reservation**  
Temporary stock hold during order creation to prevent overselling.

**Shipment**  
A delivery created for a VendorOrder.

**Tracking ID**  
Identifier provided by shipping provider to track a shipment.

---

## Authentication & Security

**OAuth**  
Third-party authentication flow used for customer login.

**JWT (JSON Web Token)**  
Signed token used for API authentication and authorization.

**Access Token**  
Short-lived token used for API requests.

**Refresh Token**  
Long-lived token used to obtain new access tokens.

---

## Infrastructure & System

**Backend**  
The Django application that enforces all business rules.

**Frontend**  
React applications that consume backend APIs (Customer, Vendor, Admin).

**Gateway**  
Nginx reverse proxy acting as the single entry point to the system.

**Worker**  
Background process that executes async tasks.

**Async Task**  
A background job executed outside the request/response cycle.

**Webhook**  
An HTTP callback sent by an external service to notify of events.

**Idempotency**  
Property of an operation that can be safely repeated without side effects.

---

## Realtime & Events

**Event**  
A fact that occurred in the system (OrderCreated, PaymentConfirmed).

**Signal**  
Django mechanism used to trigger side effects on model changes.

**Realtime Update**  
A WebSocket message sent to frontend clients.

---

## Storage & Media

**Object Storage**  
Storage system for unstructured files (images, uploads).

**MinIO**  
S3-compatible object storage used by the system.

**Bucket**  
A logical container in object storage.

---

## Operational Concepts

**Environment Variable**  
Configuration value injected into containers at runtime.

**Docker Container**  
Isolated runtime environment for a service.

**Docker Compose**  
Tool used to define and run multi-container applications.

---

## Documentation

**Domain**  
A logical grouping of related business logic (Commerce, Money, Identity).

**Endpoint**  
An HTTP API exposed by the backend.

**State Machine**  
A strict set of allowed transitions between states.

---

## Rules

- If a term is unclear → add it here
- If behavior changes → update this file
- If code invents a new concept → document it here first

This glossary is part of the system contract.
