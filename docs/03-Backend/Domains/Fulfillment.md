# Fulfillment Domain

## Apps
- shipping
- inventory

## Responsibilities
- Shipment creation
- Shipment tracking
- Return handling
- Inventory adjustments

## Rules
- Shipping starts only after PACKED
- Shipping providers are untrusted
- Webhooks must be idempotent


`mermaid
sequenceDiagram
    participant V as Vendor
    participant API as Backend
    participant SHIP as Shipping Provider

    V->>API: Mark PACKED
    API->>SHIP: Create Shipment
    SHIP-->>API: Tracking ID
    SHIP-->>API: Status Webhook
