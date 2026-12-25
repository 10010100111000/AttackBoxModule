# Reset
TryToPwn reconstruction of HTB Reset (Linux).

- Ubuntu 22.04, Apache/PHP/SQLite, OpenSSH and netkit R-services.
- TCP ports 22, 80, 512, 513, 514.
- Web hostname: reset.trytopwn.test.
- HTB User Flag: /home/sadm/user.txt.
- HTB Root Flag: /root/root_279e22f8.txt.

Build from this directory with `docker build -t ttp-reset .`. The target and attacker images use a digest-pinned Ubuntu Jammy base, a fixed Ubuntu archive snapshot and explicit direct-package locks; see `apt-packages.lock`, `tests/attacker-packages.lock` and SOURCE-LOCK.md.

The original full PHP project was not found as a public repository. reset_password.php follows a published source listing; the vulnerable dashboard.php block follows 0xdf's Beyond Root source. index.php and remaining presentation are reconstructed from screenshots and observed behavior. See SOURCE-LOCK.md.

The original HTB machine has User and Root flags. TryToPwn adds an authenticated dashboard maintenance reference as a separate Web-stage teaching checkpoint; this is not claimed to be an original HTB feature.

`challenges/reset-web/Admin Login.md` is the Web-stage entry for this same lab; `challenges/reset/Reset.md` is the complete attack chain. Both use `lab: reset` and the same Docker target. `reset-web` is a curriculum entry, not a second machine.

## Release readiness

- The single publishable image is `labs/reset/Dockerfile`; `tests/attacker.Dockerfile` is an E2E-only client and is **not** a second Lab.
- `catalog/lab-images.json` records `reset` as `unpublished` until the shared main-branch publisher successfully uploads the image to GHCR and records its immutable version and digest. Do not set `versioned` by hand.
- `.github/workflows/reset-build.yml` checks both the full attacker chain and the shared publisher's default `--network none` startup mode. Neither target run requires `--privileged`, `--cap-add` or extra host capabilities.
- Image publication is handled by the existing `.github/workflows/lab-images.yml` after an approved main-branch integration; no Reset-specific release workflow or special runtime permissions are required. This branch does not publish automatically.
