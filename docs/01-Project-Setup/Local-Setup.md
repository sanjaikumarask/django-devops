# Local Setup

This document explains how to set up the project on a local machine.

---

## Required Tools

You must have the following installed:

- Docker (latest stable)
- Docker Compose (v2)
- Node.js (for frontend & admin panel)
- Git

Python is **not required on host** (runs inside Docker).

---

## Repository Structure (High Level)

- backend/ → Django backend
- frontend/ → Customer + Vendor frontend
- adminpanel/ → Admin frontend
- gateway/ → Nginx gateway
- docs/ → Project documentation

---

## Initial Setup

Clone the repository:
```bash
git clone <repo-url>
cd ECOMMERCE

Start all services:

docker compose up --build

This will start:

    Django backend

    Database

    Workers

    Customer frontend

    Vendor panel

    Admin panel

    Nginx gateway

Access URLs (Typical)

    Backend API: http://localhost:8000

    Customer Web: http://localhost:3000

    Vendor Panel: http://localhost:3001

    Admin Panel: http://localhost:3002

(Ports may vary based on docker-compose configuration.)
First-Time Tasks

Run migrations:

docker compose exec web python manage.py migrate

Create superuser (local only):

docker compose exec web python manage.py createsuperuser

Common Mistakes

    ❌ Running python manage.py on host

    ❌ Editing files inside containers

    ❌ Skipping migrations

    ❌ Changing env variables without restart

If something breaks, check logs first.


---

## ✅ `docs/01-Project-Setup/Environment-Variables.md`

```md
# Environment Variables

All configuration is controlled via environment variables.

These are loaded by Docker Compose.

---

## Backend Environment Variables

Common variables:

- DEBUG
- SECRET_KEY
- ALLOWED_HOSTS
- DATABASE_URL
- REDIS_URL
- JWT_SECRET
- PAYMENT_GATEWAY_KEY
- SHIPPING_PROVIDER_KEY

These are typically defined in:
- docker-compose.yml
- env/ files (if present)

---

## Frontend Environment Variables

Used by:
- frontend/
- adminpanel/

Examples:
- VITE_API_BASE_URL
- REACT_APP_API_BASE_URL

Frontend variables must be prefixed correctly to be injected.

---

## Rules

- ❌ Never commit real secrets
- ❌ Never hardcode credentials in code
- ✅ Use `.env` or Docker secrets
- ✅ Restart containers after env changes

---

## Debugging Env Issues

Check running env:
```bash
docker compose exec web env

If a variable change is not reflected:

docker compose restart web


---

## ✅ `docs/01-Project-Setup/Docker-Setup.md`

```md
# Docker Setup

This project uses Docker Compose to manage all services.

Docker is the **single source of runtime truth**.

---

## Core Services

Typical services include:
- web (Django backend)
- worker (async workers)
- db (database)
- frontend (customer + vendor)
- adminpanel
- gateway (nginx)
- minio (object storage)

---

## Build Images

```bash
docker compose build

Run this when:

    Dockerfile changes

    Dependencies change

Start Services

docker compose up

Run in background:

docker compose up -d

Stop Services

docker compose down

This stops containers but keeps data volumes.
Reset Everything (LOCAL ONLY)

docker compose down -v
docker compose up --build

⚠️ This deletes:

    Database data

    Media files

    Cached data

Never do this in production.
Logs

All services:

docker compose logs -f

Backend only:

docker compose logs -f web

Workers:

docker compose logs -f worker

Exec Into Backend Container

docker compose exec web bash

Use for:

    Django commands

    Inspecting runtime state

Never install packages manually inside containers