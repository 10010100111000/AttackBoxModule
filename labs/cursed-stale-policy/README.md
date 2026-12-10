# Cursed Stale Policy

## Runtime

- Service: CSP Analyser
- Entry port: `8000/tcp`
- Main application: Fastify
- Supporting services: Redis and Bull worker
- Review browser: Chromium
- Scope: Web-only; no SSH access, Linux privilege escalation or container escape is required.

## Build and run

```bash
$ docker build -t ttp-cursed-stale-policy -f labs/cursed-stale-policy/Dockerfile labs/cursed-stale-policy
$ docker run -d --name cursed-stale-policy --memory 1536m --cpus 2 --pids-limit 384 --security-opt no-new-privileges -p 127.0.0.1:8000:8000 ttp-cursed-stale-policy
$ docker inspect -f '{{.State.Health.Status}}' cursed-stale-policy
```

The application listens on port 8000. The container health check must report `healthy`.

## Flag

The administrator Flag is generated as a versioned release artifact under `flags/releases/` and baked into `/flag.txt`. Startup validates the baked value. The runtime does not accept a Flag environment variable or generate a replacement value.

## Further details

Internal research, implementation notes, browser acceptance evidence and real exploitation test results are maintained in `reports/cursed-stale-policy/`.
