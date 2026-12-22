# Commerce Domain

## Apps
- products
- cart
- orders
- inventory
- reviews

## Responsibilities
- Product catalog
- Cart lifecycle
- Order creation
- VendorOrder splitting
- Inventory reservation
- Reviews

## Invariants
- Inventory must be reserved before payment
- One VendorOrder per vendor per order
- Cart is ephemeral
- Reviews only after delivery

This is the **core revenue domain**.




```mermaid
sequenceDiagram
    participant C as Customer
    participant API as Orders API
    participant INV as Inventory
    participant DB as Database

    C->>API: Create Order
    API->>INV: Reserve Stock
    INV-->>API: OK
    API->>DB: Create Order
    API->>DB: Create VendorOrders
    API-->>C: Order PLACED
