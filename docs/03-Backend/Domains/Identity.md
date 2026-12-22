# Identity Domain

## Apps
- accounts
- vendor_panel
- adminpanel_api

## Responsibilities
- Authentication
- Authorization
- Token management
- Role enforcement

## Flows
- OAuth login (customers)
- Credential login (vendor/admin)
- JWT refresh

Rule: identity logic must never depend on frontend state.



`mermaid
sequenceDiagram
    participant U as User
    participant FE as Frontend
    participant API as Auth API
    participant DB as Database

    U->>FE: Login
    FE->>API: Credentials / OAuth token
    API->>DB: Validate user
    DB-->>API: User + role
    API-->>FE: JWT tokens
