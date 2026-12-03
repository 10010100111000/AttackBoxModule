# Ledger - Invoice Management System

## Source and implementation boundary

- Upstream: [KushagraJain17/Invoice-Management-System](https://github.com/KushagraJain17/Invoice-Management-System), MIT, pinned to commit `0cf5d2dd7058d7a206e8aec4bb24919b133756c9`.
- The real Flask/Jinja/SQLAlchemy application provides seller dashboards, customer/product/invoice CRUD, PDF generation and administrator seller management.
- This Lab uses SQLite instead of the upstream MySQL service to keep one small container. SMTP-dependent OTP registration is replaced with local seller registration; the upstream seller model and login flow remain.
- Three explicit TryToPwn training modifications are applied at build time. They are not upstream CVEs: invoice detail misses its seller ownership check; invoice creation accepts a foreign seller's product ID; the seller directory checks login but misses the administrator role check.
- Flags are stored in ordinary customer, product and seller business records. There are no Flag-specific routes or readback helpers.

## Runtime

- HTTP: TCP 8000
- Health: `GET /healthz`
- One Docker image and one target container; SQLite persists at `/var/lib/ledger/ledger.sqlite3`.
- Demo seller: `alex@ledger.local / ledger2026`.
- Demo admin: `admin@admin.com / admin`.
- Build: `docker build -t ttp-ledger -f labs/ledger/Dockerfile labs/ledger`.

## Normal business route verification

| Source page / control | Route | Expected behaviour | Actual validation | Result |
|---|---|---|---|---|
| Health check | `GET /healthz` | App and SQLite respond | Docker healthcheck receives `ok` | PASS |
| Seller login | `POST /login` | Establish seller session | E2E signs in as Alex Morgan | PASS |
| Seller dashboard | `/seller` | Show current seller metrics | E2E checks welcome state | PASS |
| Product list | `/seller/products` | List only owned products | E2E confirms own product and no foreign product | PASS |
| Customer list | `/seller/customers` | List only owned customers | E2E confirms own customer and no foreign customer | PASS |
| Invoice list | `/seller/invoices` | List seller invoices | E2E checks list and created invoices | PASS |
| Create invoice | `POST /seller/invoices/create` | Persist invoice, items, tax and stock changes | E2E creates an invoice using own customer and product | PASS |
| Invoice detail | `/invoice/<id>` | Render invoice and line items | E2E opens the newly created invoice | PASS |
| Seller registration | `POST /register` | Create and sign in a seller without external SMTP | E2E registers a second seller | PASS |
| Admin dashboard/edit | `/admin`, `/admin/sellers/<id>/edit` | Admin can manage sellers; seller is denied | E2E checks admin allow and seller deny | PASS |

## Vulnerable stage map

1. **Invoice archive:** authenticated seller reads another seller's invoice. The private customer record contains Flag 1.
2. **Stock transfer:** invoice creation accepts a foreign seller's product identifier. The invoice detail page renders the restricted product name containing Flag 2.
3. **Office directory:** an ordinary seller can read the admin seller directory and its confidential seller record containing Flag 3. Admin mutation routes remain protected.

## Resource and CI evidence

Latest full validation: [GitHub Actions run #47138467655](https://github.com/10010100111000/AttackBoxModule/actions/runs/47138467655).

- Runtime image: **148,698,024 bytes** (about 141.8 MiB).
- Startup memory sample: **56.7 MiB**.
- Process count sample: **3 PIDs**.
- One target container, limited to 768 MiB RAM, 2 CPUs and 256 PIDs in CI.
- Real HTTP tests verified all three Flag stages, normal invoice creation, tenant-scoped lists, registration and the admin authorization negative control.

### Browser rendering and interaction validation

[Desktop/mobile Chromium run #47138467655](https://github.com/10010100111000/AttackBoxModule/actions/runs/47138467655) passed against the same single target container.

- 15 screenshots captured: login, seller dashboard, products, customers, invoice list/create/detail, admin dashboard/seller list/edit, and mobile dashboard/products/customers/invoices/invoice creation.
- Desktop viewport: 1440 × 1000; mobile viewport: 390 × 844.
- No horizontal document overflow, clipped navigation, or back-button/brand overlap.
- Zero JavaScript page errors and zero first-party HTTP errors.
- Customer add/cancel and invoice product selection/total calculation were exercised.
- [Download/view the 15-page screenshot artifact](https://github.com/10010100111000/AttackBoxModule/actions/runs/47138467655/artifacts/15743060196) (retained by Actions for 7 days).

Chromium and Playwright run only on the GitHub Actions runner. Neither is installed in or published with the target image.

The source patch checks exact upstream code blocks during image build. Docker build, startup/health, normal business paths, all three real HTTP Flag stages, and desktop/mobile browser checks passed in Actions. Worker deployment is outside this Lab repository task.
