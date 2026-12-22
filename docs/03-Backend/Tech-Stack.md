# Backend Tech Stack

## Frameworks
- Python 3
- Django
- Django REST Framework

## Data
- PostgreSQL (primary database)
- Redis (caching / async support)

## Async & Realtime
- Background workers (Celery-style)
- Kafka-style event publishing
- Django Channels / WebSockets

## Integrations
- Payment gateways
- Shipping providers
- OAuth providers (Google, Facebook)

## Architecture Choice
- Monolith by design
- Domain separation inside one codebase
- Async workers for side effects, not microservices
