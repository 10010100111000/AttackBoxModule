# BoardLight — ERP business preview

Status: development preview only; not a production Lab, not an original-machine reproduction.

Upstream: [Dolibarr](https://github.com/Dolibarr/dolibarr), [official Docker packaging](https://github.com/Dolibarr/dolibarr-docker), [24.0.4 release](https://github.com/Dolibarr/dolibarr/releases/tag/24.0.4). Use the current stable release verified at selection time; review updates and advisories before publishing.

The actual upstream ERP frontend/backend and database are used. The development Compose setup enables upstream demo data and standard customer, product, order, invoice and stock modules. No mock endpoints. Demo records and module availability must be verified in a running instance.

## Run locally

From this directory, supply unique development credentials:

```sh
export DB_ROOT_PASSWORD="$(openssl rand -hex 24)"
export DB_PASSWORD="$(openssl rand -hex 24)"
export ADMIN_PASSWORD="$(openssl rand -hex 24)"
docker compose up -d
```

Open http://127.0.0.1:18080 with the admin account and generated password. The database has no published port. Do not expose the preview publicly.

## Acceptance

- [ ] Upstream images pull and both services start.
- [ ] Installation completes and login screen responds.
- [ ] Authenticated normal business flows: customer creation, product creation, order and invoice creation.
- [ ] Record persistence and clean restart.
- [ ] Measure image size, memory usage and startup duration.
- [ ] Review secure single-container packaging against platform constraints.

Stop locally with `docker compose down`. For a disposable environment, `docker compose down -v` also removes the local preview database and documents.

The two-service Compose file is only an upstream-compatible development reference, not a Worker deployment. Do not register this as a Lab or publish challenge answers until the actual platform packaging and acceptance are complete. No vulnerable-version setup, exploitation chain, privilege escalation, or attack E2E is included.
