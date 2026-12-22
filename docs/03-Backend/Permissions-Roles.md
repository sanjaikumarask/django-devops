# Permissions & Roles

## Roles
- Customer
- Vendor
- Admin
- System (workers, webhooks)

## Enforcement Rules
- All permissions are enforced server-side
- Frontend role checks are advisory only
- Ownership is verified on every request

## Role Capabilities

### Customer
- Browse products
- Manage cart
- Place orders
- Make payments
- Write reviews (after delivery)

### Vendor
- View VendorOrders
- Update VendorOrder status
- Manage own products
- View earnings (read-only)

### Admin
- View all data
- Override order states
- Trigger refunds
- Manage vendors and payouts

### System
- Process async tasks
- Handle webhooks
- Perform retries

Rule: if permission logic leaks to frontend, it is a bug.
