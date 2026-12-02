# BoardLight — ERP business preview

Status: development preview only, not an original-machine reproduction or a production Lab.

Uses [Dolibarr 24.0.4](https://github.com/Dolibarr/dolibarr/releases/tag/24.0.4) and its official Docker packaging, with MariaDB installed in the same image. One container runs Apache/PHP and MariaDB under a signal-forwarding init and lifecycle wrapper. MariaDB listens only on container loopback. The upstream application is unchanged. Review upstream security updates before publication.

## Local development

```sh
export DB_PASSWORD="$(openssl rand -hex 24)"
export ADMIN_PASSWORD="$(openssl rand -hex 24)"
export INSTANCE_ID="$(openssl rand -hex 24)"
docker compose up --build -d
docker compose ps
```

Open http://127.0.0.1:18080 and log in with admin and the generated password. Compose is only a convenient launcher for **one** container; no second database service is defined. Keep the credentials unchanged for restarts of the same container. The preview binds HTTP to host loopback only. Do not expose it publicly.

Demo import is disabled to avoid fetching records at first boot. A CLI-only fixture script calls the upstream ERP business classes to create three fictional customers, three products, three draft orders and three draft invoices with linked line items. A completion marker is required by the health check. If initial seeding fails, discard the disposable container before retrying.

## Acceptance gates (CI configured; result pending)

- Build the image and verify the health check.
- Confirm one running container and no published database port.
- Verify authenticated normal customer, product, order and invoice workflows.
- Verify synthetic records, persistence across container restart, image size and memory usage. Startup duration remains to be measured.
- Validate graceful shutdown and startup failure handling.

Stop using `docker compose down`. This preview has no managed persistent database volume; removal of the container removes its database.

The branch-only workflow builds the image, tests authenticated list pages against the fixtures, and repeats the test after restart. The tests do not publish an image.

No Lab or Challenge registration, worker changes, vulnerable-version configuration or attack E2E is included. Do not merge or publish as a completed Lab.
