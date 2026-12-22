# Project Commands & Operations

This file contains **all safe and required commands** to run, manage, and debug the project.

If a command is not written here, **do not run it**.

---

## Django Commands (Inside Docker Only)

Start Django shell:
```bash
docker compose exec web python manage.py shell


Create migrations:

docker compose exec web python manage.py makemigrationsApply migrations:


Run all tests:

docker compose exec web pytest apps -v  




Run tests for a specific app:

docker compose exec web pytest apps/orders


Create superuser (local/dev only):

docker compose exec web python manage.py createsuperuser


Rule: never modify production data manually.

Docker Commands

Build services:

docker compose build


Start services:

docker compose up


Start services in background:

docker compose up -d


Stop services:

docker compose down


Rebuild from scratch (⚠️ destructive, local only):

docker compose down -v
docker compose build
docker compose up


View logs:

docker compose logs -f


View backend logs only:

docker compose logs -f web


Enter backend container:

docker compose exec web bash

Debugging Checklist

Backend not starting:

docker compose logs web


Migration problems:

docker compose exec web python manage.py showmigrations


500 API errors:

Check backend logs

Read stack trace

Reproduce via API (not frontend)

Orders / Payments incorrect:

Verify Order status

Verify VendorOrder status

Verify Ledger entries

Open Django shell:

docker compose exec web python manage.py shell


Workers not processing:

docker compose logs worker


Webhook issues:

Validate signature

Check idempotency

Look for duplicate events




