# Order Lifecycle

## Customer Order
PLACED → CONFIRMED → PAID → COMPLETED

Failure Paths:
- Inventory failure → REJECTED
- Payment failure → CANCELLED

## Vendor Order
PLACED → ACCEPTED → PACKED → SHIPPED → DELIVERED

Rules:
- Strict state machine
- No skipping states
- Admin override required after PACKED


Mermaid – Order State Machine


stateDiagram-v2
    [*] --> PLACED
    PLACED --> CONFIRMED
    CONFIRMED --> PAID
    PAID --> COMPLETED

    PLACED --> CANCELLED
    CONFIRMED --> CANCELLED

Mermaid – VendorOrder State Machine


stateDiagram-v2
    [*] --> PLACED
    PLACED --> ACCEPTED
    ACCEPTED --> PACKED
    PACKED --> SHIPPED
    SHIPPED --> DELIVERED

    PACKED --> CANCELLED : Admin Override


Rules

Vendor cannot skip states

Cancellation after PACKED requires admin

State transitions are enforced server-side
