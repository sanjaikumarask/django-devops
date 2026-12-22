# Shipping Lifecycle

Shipping starts **only after VendorOrder = PACKED**.



Mermaid – Shipping Flow

sequenceDiagram
    participant V as Vendor
    participant API as Backend
    participant SHIP as Shipping Provider
    participant C as Customer

    V->>API: Mark PACKED
    API->>SHIP: Create Shipment
    SHIP-->>API: Tracking ID
    SHIP-->>API: Status Webhook
    API-->>C: Order Status Update

Rules

    Webhooks must be idempotent

    Shipping provider is never trusted blindly

    Backend reconciles final delivery state