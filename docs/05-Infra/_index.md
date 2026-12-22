# Infrastructure

This section documents **runtime infrastructure**, not application logic.

If something runs in Docker, listens on a port, or stores data — it belongs here.

## Components
- [[Docker]] — Container orchestration and service lifecycle
- [[Nginx]] — Reverse proxy and request routing
- [[MinIO]] — Object storage for media and files
- [[Async-Workers]] — Background processing and retries

## Rules
- Infra changes require container restart
- Never debug infra from application code
- Logs are the first source of truth
