# WonderCMS 3.4.2 — reflected XSS with an in-container administrator review bot

**Status: dedicated single-target black-box E2E passed** ([run 47546109031](https://github.com/10010100111000/AttackBoxModule/actions/runs/47546109031)). The test verified all public pages, contact-form validation, the target-local Chromium review bot and the exact per-instance Flag callback. This is an independent training reconstruction, not an official HTB/OffSec image.

## Training objective

- Primary topic: **reflected XSS in an HTML form-action attribute** — CVE-2023-41425.
- Intended level: **intermediate**. Players discover a normal publishing site, identify the contact form and WonderCMS, submit a crafted website URL, and use an administrator-browser XSS to obtain a private Flag.
- The vulnerable upstream index.php is unmodified WonderCMS 3.4.2 pinned to commit 65ad81405af2d27f75190805ed6c1d954d6fc72b.
- The public contact form is a separate challenge application component. It stores website submissions in an instance-local queue; it does not itself implement an XSS handler.

## Public Web surface and exploration

The target uses the real upstream WonderCMS 3.4.2 Sky theme and its native menu/page system. The startup seed now creates a small, coherent publishing-house site rather than leaving the generic upstream “Home / How to” starter copy:

| Page | Purpose |
|---|---|
| Home | Northbound Press introduction and links into the site |
| About | Publisher background and editorial approach |
| Submission Guidelines | What writers should prepare and how submissions are reviewed |
| Contact | Editorial contact information and a link to the real contact form |
| Contact form (/contact.php) | Name, email, age, country and website submission; the website is queued for the target-local admin review bot |

The old “How to” menu label is replaced with “Submission guidelines” so the navigation label, page title and content agree. The contact form has matching navigation back to the CMS pages. The black-box test visits every public page and checks that the visible navigation routes return HTTP 200. The hidden admin login and review-proof endpoint are not exposed as public navigation links.

These are deliberately modest, business-relevant pages: no unrelated blog, shop, fake catalogue or placeholder navigation is added. The upstream WonderCMS 3.4.2 index.php and Sky theme remain intact; only the native database seed supplies the site's page content and menu items.

## Correct runtime architecture

The platform starts **one target image/container**. This image runs two unprivileged service processes:

1. **PHP / WonderCMS** (www-data): public site, real contact form, original vulnerable CMS, and /review-proof.php. The Flag endpoint is protected by the native WonderCMS administrator PHP session.
2. **Admin Review Bot** (wcmsbot): a separate Python process with a real Chromium Headless Shell (controlled via DevTools Protocol). It polls the contact queue, logs into WonderCMS with the instance's private admin account, and visits each submitted website URL in the admin browser.

The bot extracts only the submitted URL's path/query and visits it on the local WonderCMS origin; it never navigates to the submitted hostname. The injected script can read the admin-only Flag using the admin session and exfiltrate it to the player's listener on the same private per-user lab network. The player then submits that Flag to trytopwn.

The target image owns the review bot and browser. The external test client exists only in CI to verify the real network path; it is not part of the target image or delivery. Platform orchestration and answer checking are outside this repository-side CI.

### Process isolation inside the target

- PHP runs as www-data; the bot runs as a separate wcmsbot user.
- The Flag file is readable only by the PHP service account; the bot does not open or read it from disk. It obtains the Flag only through the authenticated browser session and the vulnerable XSS path.
- Chromium Headless Shell runs as the unprivileged wcmsbot user with a temporary per-review profile, no host mounts and no Docker socket. Default Docker seccomp blocks the Chromium user-namespace sandbox in CI, so the bot uses --no-sandbox within its isolated per-player target container. This weakens defense in depth: a browser exploit could reach the wcmsbot account. The target must never be privileged, share the host network, mount host files, or have access to the Docker socket; production deployment must confirm this threat model or provide a compatible sandbox.
- The bot accepts only absolute HTTP(S) URLs but discards the submitted authority, visiting only the local app path. The intended exfiltration destination is the learner's private AttackBox address on that instance's isolated lab network.
- Contact submissions are queued atomically with a bounded pending queue; each browser review has a page-load timeout and a short visit window.
- Container reset clears the admin session, bot profile, queue and instance Flag.

## Sources and fidelity

- Upstream WonderCMS release: https://github.com/WonderCMS/wondercms/releases/tag/3.4.2
- CVE advisory: https://github.com/advisories/GHSA-58rr-37rr-r6h5
- Original disclosure: https://gist.github.com/prodigiousMind/fc69a79629c4ba9ee88a7ad526043413
- HTB Sea's public writeup documents the same real pattern: public contact form stores a submitted website, an admin headless browser visits it, and the reflected WonderCMS XSS executes in that browser: https://0xdf.gitlab.io/2024/12/21/htb-sea.html
- WonderCMS upstream MIT license is retained in the image at /srv/wcms/LICENSE-WonderCMS.

## Build and isolated local test

    docker build -t ttp-wondercms-xss:dev -f labs/wondercms-xss/Dockerfile labs/wondercms-xss
    docker network create --internal wcms-lab
    docker run -d --name wcms-target --network wcms-lab --memory 512m --cpus 1 --pids-limit 256 \
      -e WONDERCMS_REQUIRE_PRIVATE_FLAGS=1 \
      -e WONDERCMS_ADMIN_PASSWORD='use-a-private-test-password' \
      ttp-wondercms-xss:dev

Connect the AttackBox to the same private per-user lab network and submit a URL through /contact.php. Do not publish the target's vulnerable HTTP port to the public Internet.

## Acceptance criteria

The disposable CI client must:
1. Browse the public site and contact form without knowing the admin password.
2. Confirm direct anonymous requests to /review-proof.php are forbidden and /data/database.js is not public.
3. Submit a URL containing the original WonderCMS reflected-XSS vector through the normal contact form.
4. Receive the private per-instance Flag at its own listener after the target-local admin bot visits the URL. The CI client must never receive the admin password or read target files.
5. Verify Flag rotation by building a new versioned target image, then recreating the target sequentially with the new image and answer.

The Headless Shell is part of the **target image**, not the CI-only tester. ChromeDriver and the full Chromium browser are deliberately omitted from the target image; the bot uses Pyppeteer over the Chrome DevTools Protocol. Separate CI-only attacker/browser test images may be built locally on the GitHub runner to test the target. They are never pushed to a registry or delivered. The measured target image is 316,408,833 bytes (about 301.8 MiB). The main size cost is the real Chromium Headless Shell required for the target-local administrator browser. The full Chromium browser and ChromeDriver are deliberately omitted, and the CI-only attacker image is not included in this measurement.

## CI and delivery boundary

The dedicated black-box CI must pass the complete target-to-bot-to-Flag path. Only the WonderCMS target image is a deliverable. The attacker and browser helper images are disposable CI-only test fixtures and must never be published to GHCR or treated as Lab images. Worker deployment and runtime verification are handled separately.

## Headless Shell optimization

The runtime image is based on Alpine 3.23 to use the stable `chromium-headless-shell` package. It deliberately does **not** install `chromium-chromedriver`, since that package depends on the full `chromium` browser. Bot automation uses `pyppeteer==2.0.0` with the explicit system executable `/usr/bin/chromium-headless-shell`; it does not download another browser. The bot remains in the same target container and does not use Worker for reviews or Flags.

Run the CI end-to-end attacker-path test before marking the Lab complete. Actual target image size and memory must be measured from the built target image; do not include CI helper image sizes in the Lab's delivery metrics.


## Contact form validation

The contact form now preserves the visitor's entered values when server-side validation fails, with all values HTML-escaped before they are placed back into the form. Age uses a numeric control with the same 1–120 range enforced by the backend. After a successful queue operation the form is cleared. Queue-full and queue-write failures are rendered as inline form feedback rather than HTTP 503 error pages. The black-box test checks validation feedback and the successful submission handoff.
