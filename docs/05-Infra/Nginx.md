# Nginx Gateway

Nginx acts as the **single entry point** to the system.

Clients never talk directly to backend containers.

---

## Responsibilities
- Route requests to correct service
- Serve static assets
- Forward API requests to backend
- Terminate client connections

---

## Typical Routing

- /api/* → Django backend
- /admin/* → Admin Panel
- / → Customer frontend
- /vendor/* → Vendor panel

---

## Headers & Forwarding

Nginx forwards:
- Client IP
- Host headers
- Authorization headers

Backend must never trust headers blindly.

---

## Rules
- Nginx contains no business logic
- Any routing change must be documented
- Restart gateway after config change
