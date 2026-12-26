# Devvortex — Joomla 4.2.6 Web-only training lab

This is a deliberately vulnerable, local-only reproduction of the Web entry path from HTB Devvortex. It uses the official Joomla 4.2.6 package and the real CVE-2023-23752 configuration disclosure behavior.

## Scope

This platform version is intentionally **Web-only**:

- Host-header virtual-host discovery
- Joomla 4.2.6 version identification
- Unauthenticated configuration disclosure (CVE-2023-23752)
- Joomla Super User login using the disclosed configuration credential
- Cassiopeia template editor and PHP execution as `www-data`
- One Web Flag at `/home/www-data/user.txt`

It does not include SSH, Linux credential pivoting, Apport, container escape or a Root Flag. Those stages belong to the original full Linux machine and are deliberately excluded from this Web curriculum variant.

## Architecture

One Ubuntu 22.04 container runs nginx, PHP 8.1-FPM, MariaDB and the unmodified Joomla 4.2.6 application. MariaDB listens only on loopback. Two HTTP virtual hosts share port 80:

- `devvortex.ttp`: complete five-page Esigned-based public agency website, with original static image/CSS/JS assets and working contact/newsletter forms
- `dev.devvortex.ttp`: real Joomla CMS

The official Joomla 4.2.6 archive is downloaded during the disposable build stage and checked against its published MD5 before being copied into the runtime image. The vulnerable endpoint and administrator/template functionality are provided by Joomla itself; no mock API or fake CMS is used.

## Build and run

```bash
docker build --pull -t devvortex-lab .
docker run --rm -d --name devvortex-lab -p 127.0.0.1:8080:80 devvortex-lab
```

The public Nginx default site is accessible at `http://127.0.0.1:8080/` without a hosts mapping. Once the separate Joomla VHost has been discovered by HTTP Host enumeration, map only its name to use the browser:

```text
127.0.0.1 dev.devvortex.ttp
```

Then open `http://dev.devvortex.ttp:8080/administrator/`. With curl or ffuf, the target IP and an explicit Host header work without hosts changes.

Do not publish this intentionally vulnerable service to a public interface. Use an isolated machine or private lab network.

## Flag lifecycle

`labs/devvortex/release.json` records the current release version. To prepare a new release, update that version on the Lab's PR branch, run `scripts/generate_devvortex_release.py --version <version>`, and commit the pointer, version Manifest, target seed and Challenge answer together. Re-running the same version reuses its Manifest Flag; a new version creates a new Flag and Manifest. The PR E2E verifies the committed release set before creating a separate ephemeral CI Flag. The version pointer does not trigger a main-branch workflow: merging to `main` does not generate or modify Flags or Challenge content; the shared `lab-images.yml` workflow only builds and publishes the already-validated image. The Dockerfile copies the committed Flag seed to `/home/www-data/user.txt`, owned by `www-data` with mode `0400`.

## Checks

```bash
docker inspect --format '{{json .State.Health}}' devvortex-lab
bash tests/smoke.sh http://127.0.0.1:8080
```

The Lab-specific workflow `.github/workflows/devvortex-e2e.yml` uses independent attacker containers on an internal Docker network. The attacker receives only the target IP, requests the default public site, derives the base domain from its Contact email, and discovers the Joomla vhost through HTTP Host requests. It then performs the actual configuration disclosure, Joomla administrator login, template-editor save, command execution identity check and exact Flag retrieval. No target DNS alias is preconfigured. The attacker does not mount the target filesystem, use the Docker socket or call `docker exec`.

A successful image build, healthcheck or ordinary smoke test alone is not a full E2E pass.

## Files

- `Dockerfile`: multi-stage official Joomla download and minimal Web runtime
- `config/nginx.conf`: Host-header virtual hosts and PHP-FPM routing
- `scripts/start.sh`: MariaDB bootstrap, real Joomla schema and user initialization
- `scripts/healthcheck.sh`: nginx, Joomla and MariaDB health
- `tests/smoke.sh`: normal HTTP and Joomla disclosure regression checks
- `tests/vhost-discovery.py`: independent HTTP Host enumeration from the public contact page
- `exploit.py`: independent network-only player
- `writeup.md`: optional Lab-level attack-chain reference; the player Challenge has its own Writeup
- `challenges/devvortex/Devvortex.md`: player-facing Challenge with guided Questions and one Flag
- `challenges/devvortex/writeup.md`: Chinese Challenge-specific walkthrough synchronized with the player Challenge
- `flags/user.txt`: generated Web Flag seed
