# Frontend Applications

This project contains **three independent frontend applications**.
They share backend APIs but have **strictly separated roles**.

## Applications
- [[Customer-Web]]
- [[Vendor-Panel]]
- [[Admin-Panel]]

## Global Rules
- Frontend never enforces business rules
- Frontend never mutates money or order state directly
- Backend is the single source of truth
- Role separation is mandatory (Customer ≠ Vendor ≠ Admin)
