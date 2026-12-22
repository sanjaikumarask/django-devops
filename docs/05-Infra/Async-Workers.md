# Async Workers

Async workers process **non-blocking tasks** outside request/response flow.

---

## Responsibilities
- Payment verification
- Inventory synchronization
- Ledger reconciliation
- Notifications
- Webhook retries

---

## Why Workers Exist
- Keep APIs fast
- Isolate failures
- Allow retries without user impact

---

## Execution Model
- Tasks triggered by signals or events
- Workers consume tasks from queue
- Tasks may retry on failure

---

## Rules
- Tasks must be idempotent
- Tasks must be retry-safe
- Tasks must not assume current state
- Failure must not corrupt data

---

## Monitoring
Check worker logs:
```bash
docker compose logs worker
