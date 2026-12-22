# Data Flow

This document shows **how data moves through the system**.

All writes go through the backend.
No client writes data directly.


sequenceDiagram
    participant C as Customer
    participant FE as Frontend
    participant API as Backend API
    participant INV as Inventory
    participant PAY as Payment
    participant LED as Ledger

    C->>FE: Place Order
    FE->>API: POST /orders/create
    API->>INV: Reserve Stock
    INV-->>API: OK
    API->>PAY: Create Payment
    PAY-->>API: Payment Success
    API->>LED: Create Ledger Entry
    API-->>FE: Order Confirmed

Rules

Inventory must succeed before payment

Ledger is written after payment

Any failure aborts downstream steps