# Docker Infrastructure

Docker Compose is the **single runtime definition** of the system.

No service is supported outside Docker.

---

## Core Containers

Typical services:
- web → Django backend
- worker → async background workers
- db → database
- frontend → customer + vendor frontend
- adminpanel → admin frontend
- gateway → Nginx reverse proxy
- minio → object storage

---

## Volumes

Used for:
- Database persistence
- Media uploads
- Cached data

Volumes persist across restarts.
Removing volumes deletes data.

---

## Networking

- All containers communicate via Docker network
- Services are addressed by container name
- Only Nginx exposes ports externally

---

## Rules
- Never install packages manually inside containers
- Always rebuild images after dependency changes
- Restart containers after env changes
