# Payment Lifecycle

## Steps
1. Payment intent created
2. Gateway authorization
3. Payment capture
4. Ledger entry written

## Failure Handling
- Capture failure → order cancelled
- Ledger mismatch → retry worker

Ledger is the source of truth.

# Payment Lifecycle

Payments are **event-driven**, not synchronous UI actions.

Mermaid – Payment Flow

sequenceDiagram
    participant FE as Frontend
    participant API as Backend
    participant PG as Payment Gateway
    participant LED as Ledger

    FE->>API: Create Payment
    API->>PG: Payment Intent
    PG-->>API: Payment Success
    API->>LED: Write Ledger Entry
    API-->>FE: Payment Confirmed

Failure Handling

    Gateway failure → Order cancelled

    Ledger failure → Retry worker

    Ledger is append-only