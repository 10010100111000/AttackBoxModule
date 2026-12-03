# Ledger - Invoice Management System

Pinned MIT upstream: https://github.com/KushagraJain17/Invoice-Management-System at 0cf5d2dd7058d7a206e8aec4bb24919b133756c9.

Real Flask/Jinja/SQLAlchemy seller dashboard, customer/product/invoice CRUD and admin seller directory. SQLite replaces MySQL to keep one small container. Local seller signup replaces the upstream SMTP-dependent OTP workflow.

Training-only changes (not upstream CVEs): (1) invoice detail misses seller ownership validation; (2) invoice creation accepts a product primary key without checking seller ownership; (3) seller directory requires login but misses the admin role check. All three Flags live in ordinary business records, not flag endpoints.

HTTP TCP 8000; health GET /healthz. Demo seller alex@ledger.local / ledger2026. Admin default admin@admin.com / admin.

Build: docker build -t ttp-ledger -f labs/ledger/Dockerfile labs/ledger

Normal routes: /login, /register, /seller, /seller/products, /seller/customers, /seller/invoices, /seller/invoices/create, /invoice/<id>, /admin, /admin/sellers.

The source patch checks exact upstream code blocks. Full Docker build and real HTTP E2E must pass in Actions before completion. Local Docker is unavailable in the authoring environment.
