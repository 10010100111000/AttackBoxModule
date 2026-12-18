# Editorial — SSRF and GitPython privilege escalation

An independent reconstruction based on the retired Hack The Box Editorial machine. It is not an official HTB image, and its unpublished HTML/Python source is not claimed to have been recovered.

## Learning path

The player begins with the public publishing website and its book-cover preview. The preview performs a genuine server-side HTTP request and stores the returned bytes. Discover the loopback-only Flask metadata API, use the exposed onboarding information to access the real SSH service as `dev`, inspect the developer's two-commit Git history, recover the removed production credential, then audit the restricted sudo rule and vulnerable GitPython 3.1.29 deployment helper.

## Source-backed Web surface review

Public references:
- 0xdf: https://0xdf.gitlab.io/2024/10/19/htb-editorial.html
- Jacob Krell: https://jacobkrell.com/writeups/ctf-writeups/htb-machines/editorial

The original public site is deliberately small. The references and directory enumeration confirm the three public pages: the home page, About, and Publish with us (/upload). The home page also displayed a search box and newsletter signup; 0xdf observed that neither submitted useful data. No additional public business pages were found, so this reconstruction does not invent an unrelated blog, catalogue or account portal.

| Page / element | Reconstructed behavior |
|---|---|
| Home | Publishing-house landing page, search control and newsletter section |
| About | Original short editorial introduction and contact email |
| Publish with us | Book information form, cover URL/file selection and preview |
| Search | Returns a clear “not available” message instead of silently doing nothing |
| Newsletter | Explains that delivery is not connected; does not pretend to subscribe anyone |
| Submission status | TTP teaching extension: checks a real locally stored submission by private receipt |

The original contact address is represented with the reserved editorial.test domain rather than an .htb hostname. The submission-status page is an explicitly documented TTP extension, not a claim about the original HTB site. Unknown or malformed receipt IDs return the normal status page with a helpful message instead of an error page.

## Real publishing workflow

The original reconstruction showed a success banner on POST /upload without storing the manuscript details. The frontend now writes validated submissions to an actual per-instance SQLite database under `/var/lib/editorial/submissions.sqlite3` (not web-accessible). Users receive an unpredictable receipt ID and can use the functional `/submission-status` page to verify that their book title, email and receipt were saved. No administrative editing workflow is fabricated. The existing cover-preview SSRF and internal metadata API remain unchanged; an optional previously generated cover path is associated with the submission only after strict opaque-ID validation. The standard test exercises valid and invalid submissions plus a receipt lookup, without exploiting any vulnerability. The normal HTML form also saves a directly uploaded PNG/JPEG cover (max 256 KB) even if the author does not press Preview; the generated receipt can display the stored cover. This is separate from the deliberately vulnerable URL-based cover-preview endpoint.

## Real components

- Flask publishing site behind Nginx, with the source-backed Home, About and Publish with us pages, plus a clearly identified TTP submission-receipt extension.
- Real server-side HTTP fetch in the book cover preview; no synthetic SSRF endpoint.
- Separate Flask metadata API bound to `127.0.0.1:5000`, not directly reachable from the attacker container.
- Native OpenSSH with `dev` and `prod` accounts.
- Two real Git commits at `/home/dev/apps`; the older commit contains the removed production credential.
- GitPython 3.1.29, native Git and a narrowly scoped sudo rule for the production clone helper. GitPython 3.1.29 is affected by CVE-2022-24439.
- Immutable versioned User and Root Flags baked into the target image at build time; the entrypoint only validates format, ownership and permissions.

This is a source-based reconstruction from public machine behavior and writeups. It does not claim to recover HTB's private original application source.

## Build

~~~sh
docker build -f labs/editorial/Dockerfile -t ttp-editorial:dev labs/editorial
~~~

For local isolated use, create an internal Docker network and run the image with its committed immutable release Flags:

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


## Immutable Flag release

The committed source of truth is `labs/editorial/flags/releases/0.1.0.json`. The two values are baked into `/home/dev/user.txt` and `/root/root.txt` at image build time. Runtime never accepts Flag environment variables, generates new values or rotates the release. From repository root, run `python3 scripts/generate_editorial_release.py --version 0.1.0 --check` to verify the manifest, seeds and Challenge answers. A future release version must be generated and reviewed in a PR; the same version always reuses its committed values.

## Automated acceptance

`.github/workflows/editorial-e2e.yml` builds the target and a separate attacker image. The independent attacker runs on an internal-only Docker network and verifies the full path from the public cover-preview workflow through the private metadata API, real SSH accounts and historical Git credential to the vulnerable GitPython deployment helper. It checks the exact immutable 0.1.0 User and Root Flag values and repeats the test on two clean instances; both must return the same committed release values. [Latest two-instance E2E passed](https://github.com/10010100111000/AttackBoxModule/actions/runs/47544461352). The target image measured 87,780,275 bytes (~83.7 MiB); runtime memory after the attack chain measured 81.64–81.83 MiB with 12 PIDs.



## Cover preview consistency

The submission form invalidates its hidden preview receipt whenever the author edits the cover URL or changes the selected file. A request-revision guard also prevents a slow, in-flight preview response from restoring a stale cover after the author has changed the input. If a fetched response is not a displayable image, the UI returns to the placeholder and explains what happened. The file picker advertises only JPEG and PNG, matching the real direct-upload validator. File-based preview rejects non-image content; the URL-based server-side fetch remains unchanged for the intentional SSRF exercise. Preview network errors now produce a visible status message instead of an unhandled browser error.
