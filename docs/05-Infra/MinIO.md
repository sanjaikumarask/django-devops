# MinIO Object Storage

MinIO is used as **S3-compatible object storage**.

It stores:
- Product images
- Uploaded documents
- Media files

---

## Why MinIO
- Local S3-compatible storage
- Same API as cloud object storage
- Easy local + production parity

---

## Access Pattern
- Backend generates upload URLs
- Clients upload/download via backend-controlled URLs
- Direct public writes are not allowed

---

## Buckets
Typical buckets:
- media
- uploads

Bucket policies are restrictive by default.

---

## Rules
- Never expose MinIO credentials to frontend
- All access goes through backend
- Files are immutable once uploaded
