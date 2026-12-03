# Editorial — SSRF and GitPython privilege escalation

An independent reconstruction based on the retired Hack The Box Editorial machine. It is not an official HTB image, and its unpublished HTML/Python source is not claimed to have been recovered.

## Learning path

The player begins with the public publishing website and its book-cover preview. The preview performs a genuine server-side HTTP request and stores the returned bytes. Discover the loopback-only Flask metadata API, use the exposed onboarding information to access the real SSH service as `dev`, inspect the developer's two-commit Git history, recover the removed production credential, then audit the restricted sudo rule and vulnerable GitPython 3.1.29 deployment helper.

## Real publishing workflow

The original reconstruction showed a success banner on POST /upload without storing the manuscript details. The frontend now writes validated submissions to an actual per-instance SQLite database under `/var/lib/editorial/submissions.sqlite3` (not web-accessible). Users receive an unpredictable receipt ID and can use the functional `/submission-status` page to verify that their book title, email and receipt were saved. No administrative editing workflow is fabricated. The existing cover-preview SSRF and internal metadata API remain unchanged; an optional previously generated cover path is associated with the submission only after strict opaque-ID validation. The standard test exercises valid and invalid submissions plus a receipt lookup, without exploiting any vulnerability. The normal HTML form also saves a directly uploaded PNG/JPEG cover (max 256 KB) even if the author does not press Preview; the generated receipt can display the stored cover. This is separate from the deliberately vulnerable URL-based cover-preview endpoint.

## Real components

- Flask publishing site behind Nginx, with Home, About, Publish with us and a real submission-receipt lookup page.
- Real server-side HTTP fetch in the book cover preview; no synthetic SSRF endpoint.
- Separate Flask metadata API bound to `127.0.0.1:5000`, not directly reachable from the attacker container.
- Native OpenSSH with `dev` and `prod` accounts.
- Two real Git commits at `/home/dev/apps`; the older commit contains the removed production credential.
- GitPython 3.1.29, native Git and a narrowly scoped sudo rule for the production clone helper. GitPython 3.1.29 is affected by CVE-2022-24439.
- Per-instance User and Root Flags injected at startup.

This is a source-based reconstruction from public machine behavior and writeups. It does not claim to recover HTB's private original application source.

## Build

~~~sh
docker build -f labs/editorial/Dockerfile -t ttp-editorial:dev labs/editorial
~~~

For local isolated use, create an internal Docker network and provide both instance Flags:

~~~sh
docker network create --internal editorial-lab
docker run -d --name editorial-target --network editorial-lab \
  --memory 512m --pids-limit 192 \
  -e EDITORIAL_REQUIRE_PRIVATE_FLAGS=1 \
  -e EDITORIAL_STATIC_USER_FLAG='TTP{instance_user_answer}' \
  -e EDITORIAL_STATIC_ROOT_FLAG='TTP{instance_root_answer}' \
  ttp-editorial:dev
~~~

Do not publish the target ports to the public Internet. No privileged mode, host networking, Docker socket or host filesystem mount is required.

## Automated acceptance

`.github/workflows/editorial-e2e.yml` builds the target and a separate attacker image. The independent attacker runs on an internal-only Docker network and verifies the full path from the public cover-preview workflow through the private metadata API, real SSH accounts and historical Git credential to the vulnerable GitPython deployment helper. It checks the exact User and Root Flag values supplied to each instance and repeats the test on two clean instances with different values. [Latest two-instance E2E passed](https://github.com/10010100111000/AttackBoxModule/actions/runs/46053249839). The target image measured 87,773,952 bytes (~83.7 MiB); runtime memory after the attack chain measured 81.43–81.66 MiB with 12 PIDs.



## Cover preview consistency

The submission form invalidates its hidden preview receipt whenever the author edits the cover URL or changes the selected file. This prevents a previously previewed cover from being silently attached to a different manuscript cover. The file picker now advertises only JPEG and PNG, matching the real direct-upload validator. File-based preview rejects non-image content; the URL-based server-side fetch remains unchanged for the intentional SSRF exercise. Preview network errors now produce a visible status message instead of an unhandled browser error.
