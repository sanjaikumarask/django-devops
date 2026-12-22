# System Overview

## Architecture Style
- Django monolith
- Domain-driven apps
- Async workers for side effects
- Realtime updates via WebSockets

## Clients
- Customer Web
- Vendor Panel
- Admin Panel

## Core Principle
Backend is the **single source of truth**.
Frontends only orchestrate API calls.


flowchart LR
    Customer[Customer Web]
    Vendor[Vendor Panel]
    Admin[Admin Panel]

    Backend[Django Backend]
    DB[(Database)]
    Worker[Async Workers]
    External[External Services]

    Customer --> Backend
    Vendor --> Backend
    Admin --> Backend

    Backend --> DB
    Backend --> Worker
    Worker --> External
    External --> Backend
