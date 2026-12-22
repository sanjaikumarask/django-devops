# Authentication Flow

## User Types
- Customer
- Vendor
- Admin

## Mechanism
- OAuth for customers
- Email/password for vendor & admin
- JWT for API access



sequenceDiagram
    participant U as User
    participant FE as Frontend
    participant API as Auth API
    participant OAUTH as OAuth Provider

    U->>FE: Login
    FE->>OAUTH: OAuth Request
    OAUTH-->>FE: OAuth Token
    FE->>API: Send Token
    API-->>FE: JWT Access + Refresh

Rules

Frontend never trusts role

Backend validates JWT on every request

Expired tokens are rejected, not refreshed silently