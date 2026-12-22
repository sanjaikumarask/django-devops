# E-Commerce Platform

A full-stack, multi-tenant e-commerce platform built with a **Django backend**, **multiple React frontends**, and **Docker-based infrastructure**.

This repository contains:
- Customer storefront
- Vendor panel
- Admin panel
- Domain-driven backend
- Async workers
- Realtime updates
- Object storage
- Centralized gateway

This is **not a demo project**. It is structured like a real production system.

---

## 🧩 System Overview

### Applications
- **Customer Web** – Browse products, place orders, make payments
- **Vendor Panel** – Manage products and vendor orders
- **Admin Panel** – System-wide control, analytics, overrides
- **Backend (Django)** – Single source of truth
- **Workers** – Async processing (payments, inventory, notifications)
- **Gateway (Nginx)** – Single entry point
- **MinIO** – Object storage

---

## 📁 Repository Structure

```text
ECOMMERCE/
├── backend/        # Django backend (domains, APIs, workers)
├── frontend/       # Customer + Vendor frontend (React)
├── adminpanel/     # Admin frontend (React)
├── gateway/        # Nginx gateway
├── docs/           # Full project documentation (Obsidian / Markdown)
├── docker-compose.yml
└── README.md
