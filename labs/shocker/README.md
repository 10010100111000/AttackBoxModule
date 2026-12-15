# Shocker

Isolated Linux Docker training target. The landing page is an independent reconstruction.

## Runtime

- Alpine 3.15; GNU Bash 4.3 from the official GNU tarball with SHA-256 verification.
- Apache native mod_cgi; uptime maintenance script; unprivileged shelly account.
- OpenSSH on TCP 2222 (password, keyboard-interactive and root login disabled).
- HTTP on TCP 80. The landing page and the normal CGI response are checked by the healthcheck.
- Native sudo and Perl packages. This image intentionally retains an insecure interpreter and administrative authorization for training.

## Build and health

~~~sh
docker build -f labs/shocker/Dockerfile -t ttp-shocker:dev labs/shocker
docker run -d --name shocker --network none --memory 96m --pids-limit 96 ttp-shocker:dev
docker inspect -f '{{.State.Health.Status}}' shocker
~~~

Use a private, isolated training network when connecting an attacker sandbox. Do not publish the target ports to the Internet. No privileged mode, host networking or Docker socket is required.

## Versioned Flags

The two Flag files are baked into the image from labs/shocker/flags. The 0.1.0 Manifest records their fixed values. Startup checks format, ownership and permissions; it does not accept Flag environment variables or rotate Flags.

The audit-branch `lab-images.yml` acceptance first verifies the 0.1.0 Manifest, baked Flag seeds and all three Challenge answer mappings, then runs the three independent player scenarios (`uptime-monitor`, `maintenance-audit`, and integrated `shocker`) against separate fresh target containers. Audit-branch builds are validation-only and must not publish images; publishing is restricted to `main` pushes or explicit release dispatches.

For read-only metadata validation:

~~~sh
python3 scripts/generate_shocker_release.py --version 0.1.0 --check
~~~

For read-only release consistency validation, run `python3 scripts/generate_shocker_release.py --version 0.1.0 --check`. The audit-branch player-path acceptance is run by the Shocker case in `.github/workflows/lab-images.yml`.
