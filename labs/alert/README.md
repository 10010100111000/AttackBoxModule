# Alert — Markdown XSS administrator browser exercise

**Status: CI-baked versioned Flag and one-instance full-chain E2E are being validated.** The independent HTTP attacker exercises real target-local Chromium, stored Markdown XSS and loopback-only PHP path traversal. Not an official HTB distribution.

## Web-only learning objective

Reconstruct the observable Web behavior of retired HTB Alert: public Markdown preview, persistent share links, contact submission reviewed by an instance-local administrator browser, loopback-limited message reader, and a real filesystem path traversal in that message reader. Markdown is rendered using the real Python-Markdown parser with raw HTML passthrough, while the bot opens only shared local Markdown pages with genuine Chromium; no stub browser or simulated DOM.

The deployed training boundary is **PHP 8.2 + real Markdown parser + Chromium** in one Alpine container, with a browser process spawned only for queued reviews. The bot reads contact message files; it does not read the private Web Flag directly. A separate public user must investigate the app and discover the trust boundary.

Public original writeup evidence:
- https://0xdf.gitlab.io/2025/03/22/htb-alert.html
- https://www.youtube.com/watch?v=zSBEfW46zd0

Original Linux, Apache Basic Auth, SSH and cron privilege-escalation stages are intentionally excluded. The original PHP/private website assets are unavailable; this is independently written app glue based on public behavior, **not** a byte-for-byte copy.

## Ordinary site behavior

Contact submissions already persisted actual messages and queued administrator review, but the published contact page ignored its own `status=sent` redirect and never acknowledged success. The page now displays a real confirmation tied to the completed submission. The visible Donate control previously led to a fake amount input with no backend or payment processing; it now uses `href="#"` with an explicitly disabled label, and the nonfunctional donation form was removed. No fake checkout, extra exploit route, or false navigation is introduced. Email input is now validated before message storage. The existing Markdown upload/share and bot review remain unchanged. The HTTP acceptance verifies successful contact feedback in addition to the existing review path.

## Build and local startup

```sh
docker build -t ttp-alert:local -f labs/alert/Dockerfile labs/alert
docker run -d --name ttp-alert --memory 1100m --cpus 2 --pids-limit 256 \
  --security-opt no-new-privileges \
  -p 127.0.0.1:8080:8080 ttp-alert:local
docker inspect -f '{{.State.Health.Status}}' ttp-alert
```

The private goal remains a normal file at /opt/alert/private/web-flag.txt, not an HTTP handler that returns a Flag. CI generates a versioned Manifest, bakes the Flag into this file and synchronizes the integrated Challenge answer. The target entrypoint does not accept Flag environment variables or generate new values. Removing and recreating the target discards uploaded Markdown and contact messages but preserves the same release Flag.

## Verification and release boundary

GitHub Actions builds the genuine PHP/Markdown/Chromium image and an entirely separate HTTP-only player. The player uploads Markdown containing browser JavaScript, shares the resulting link through the contact form, and receives the exact instance Flag **only after genuine target-local Chromium executes the page and reads the private file through the loopback-only messages.php path traversal**. Public direct calls to messages.php remain forbidden. The dedicated E2E runs once against one clean instance with the exact versioned Flag from its Manifest; it checks that the baked private file and learner Challenge answer match.

The current Lab E2E gate is passed. The `.release-blocked` marker remains only for separate platform Worker/Web grading and production integration gates; those are outside this Lab-production task.

## Observed CI results

- [Full-chain one-instance CI-baked Flag E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/46173478010). The attacker is a separate container and performs all inputs over HTTP. The target-local browser is part of the target image, not Worker.
- Latest image: **309,342,409 bytes** (~295 MiB); memory after browser proof was **135.1–136.8 MiB** with 57 PIDs (1.1 GiB limit). These are point-in-time readings, not measured peak memory.
- The acceptance runner uses `--cap-drop ALL` and adds only `SETUID`/`SETGID` so the entrypoint can drop to the separate `www-data` and `alertbot` service accounts; `no-new-privileges` remains enabled. No privileged Docker mode or mounted Docker socket.
- The `.release-blocked` marker remains until separate Worker/Web grading and production integration gates are verified.
