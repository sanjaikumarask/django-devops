# Events & Signals

This project uses **signals, domain events, and workers** to handle side effects.

---

## Why Events Exist
- Keep business logic deterministic
- Avoid long synchronous requests
- Isolate failures

---

## Django Signals

Examples:
- Order created
- VendorOrder status changed
- Payment confirmed

Signals are used to:
- Trigger async tasks
- Publish domain events
- Sync ledger entries

---

## Async Tasks

Located in:
- tasks.py
- worker.py

Used for:
- Inventory sync
- Payment verification
- Notifications
- Ledger reconciliation

Rules:
- Tasks must be idempotent
- Tasks must be retry-safe
- Tasks must not assume state

---

## Event Publishing

Events may be sent to:
- Kafka / message broker
- WebSocket consumers

Events represent **facts**, not commands.
