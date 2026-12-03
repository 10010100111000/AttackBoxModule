# HTB Imagery — TryToPwn Lab

## Scope

Imagery is delivered as one Linux Docker target and one target container. The normal image-gallery application uses a client-rendered single-page UI with registration, login, image upload, gallery browsing, collection filters, image transformations, support reports and an administrator review panel.

The target contains the actual security-relevant components used by the reconstructed path:

- Flask and Werkzeug with a persistent JSON-backed application database.
- A real Chromium administrator browser running as the separate unprivileged imagerybot account.
- The report-rendering stored-XSS sink and administrator session boundary.
- The activity-log download path traversal.
- The real ImageMagick convert executable and shell-based crop handler.
- A real pyAesCrypt 6.1.1 encrypted backup.
- OpenSSH, local Linux accounts, sudo, the root crontab and cron daemon.
- A functional Charcol CLI reconstruction which manages real backup operations and root cron jobs.

## Three Flags, one image

1. **Web** — administrator review session and an existing audit record. This is a TryToPwn teaching extension; the original HTB machine has no separate Web Flag.
2. **User** — the mark account's /home/mark/user.txt.
3. **Root** — /root/root.txt, reached through the real Charcol-to-root-cron boundary.

Release Flags are versioned in labs/imagery/flags/releases/1.0.0.json. The release generator synchronizes the manifest, baked target seed and all Challenge answers. Container startup does not generate or rotate Flag values.

## Fidelity and limitations

The original complete Flask application repository and custom Charcol binary are not public. The normal UI and application glue are reconstructed from the public 0xdf analysis, route names, source excerpts and observed behavior. Charcol is a functional CLI reconstruction, not a byte-identical copy. These boundaries are recorded in source-lock.json.

The target preserves the actual vulnerability mechanisms and real tools rather than simulating their outputs. The test account hash, backup encryption, ImageMagick shell invocation, local user pivot, sudo rule and cron execution all operate on real data and processes.

## Build and run

~~~sh
docker build -t ttp-imagery:local -f labs/imagery/Dockerfile labs/imagery
docker run -d --name ttp-imagery --memory 1400m --cpus 2 --pids-limit 256 \
  -p 127.0.0.1:8000:8000 -p 127.0.0.1:2222:22 ttp-imagery:local
docker inspect -f '{{.State.Health.Status}}' ttp-imagery
~~~

HTTP is exposed on port 8000 and SSH on port 22. SSH password authentication is disabled; the intended user pivot is local su. No hosts-file changes are required.

## Ordinary application routes

| Surface | Expected behavior |
|---|---|
| / | Public landing page and navigation |
| /register, /login, /logout | Account lifecycle |
| /images, /upload_image, /uploads/<file> | Authenticated gallery and image uploads |
| /report_bug | Persist a support report and queue it for admin review |
| /admin/users, /admin/bug_reports | Admin-only account and report management |
| /admin/get_system_log | Admin activity-log download |
| /apply_visual_transform, /delete_image | Test-account image transformations and image deletion |
| /healthz | Container health endpoint |

## Acceptance

The dedicated GitHub Actions workflow builds one real target image and runs a separate disposable, non-root player container on an isolated internal network. The player registers and submits a report, waits for target-local Chromium to execute the stored XSS, reuses the stolen admin session, reads the source and encrypted backup through the actual path traversal, recovers credentials offline, triggers the real ImageMagick crop command injection, switches to mark, and exercises Charcol against the real root crontab and cron daemon.

The E2E retrieves all three Flags through player-reachable HTTP results and compares them with the immutable release Manifest and Challenge answers. The attacker helper is temporary CI infrastructure and is not included in the published target image. Worker deployment and production networking are outside this Lab's acceptance scope.
