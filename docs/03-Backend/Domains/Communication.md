# Communication Domain

## Apps
- notifications
- support

## Channels
- Email
- WebSocket notifications
- Admin alerts

## Responsibilities
- User notifications
- Support ticket handling
- Retry on failures

Communication failures must not block core flows.


`mermaid
sequenceDiagram
    participant API as Backend
    participant W as Worker
    participant U as User

    API->>W: Emit Event
    W->>U: Send Notification

