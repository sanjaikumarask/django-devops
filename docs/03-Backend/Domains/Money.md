# Money Domain

## Apps
- payments
- billing
- ledger

## Responsibilities
- Payment initiation
- Payment verification
- Ledger writes
- Refund handling
- Payout calculation

## Rules
- Ledger is append-only
- Refunds are negative ledger entries
- No balance is calculated ad-hoc

Ledger is the source of truth for money.



```mermaid
sequenceDiagram
    participant API as Backend
    participant PG as Payment Gateway
    participant LED as Ledger

    API->>PG: Create Payment Intent
    PG-->>API: Payment Success
    API->>LED: Append Ledger Entry