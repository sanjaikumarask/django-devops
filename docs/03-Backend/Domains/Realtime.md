# Realtime Domain

## Apps
- realtime
- common.kafka_client

## Responsibilities
- Live order updates
- Notification delivery
- Event broadcasting

## Rules
- Realtime is best-effort
- Backend state is authoritative
- UI must tolerate missed events




```mermaid
sequenceDiagram
    participant API as Backend
    participant RT as Realtime Layer
    participant FE as Frontend

    API->>RT: Publish Event
    RT-->>FE: WebSocket Message


