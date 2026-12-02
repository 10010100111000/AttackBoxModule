# Browsed Lab — Research and Production Plan

> Status: **deferred; not the current next Lab. Keep as a standalone HTB machine plan for possible later selection.**
>
> Candidate: Hack The Box **Browsed** · Linux · Medium · retired 2026-03-28.
>
> This is an independent TryToPwn reconstruction of the observable application and vulnerable components. The original complete VM image and complete application source are not public; do not claim this is an official source-code reproduction.

## 1. Decision summary

Browsed is not the current next Lab. The current production queue selects HTB Conversor for independent reproduction. Browsed remains a separate candidate and must not be combined with Conversor or any other machine. It has a clear teaching increment over the existing Headless, Cursed Stale Policy and browser-XSS Labs:

- Manifest V3 browser-extension service workers and their host permissions.
- A user-supplied extension running in a real headless browser as a browser-context internal-fetch primitive.
- Browser debug/network logs as an information-disclosure and internal-vhost discovery surface.
- Bash arithmetic evaluation injection through the real `[[ "$1" -eq N ]]` comparison in a maintenance script.
- CPython 3.12 timestamp-based bytecode cache poisoning through a world-writable `__pycache__` used by a sudo-authorized Python script.

Qualitative selection review is strong: the machine adds a real Manifest V3 browser-extension/internal-fetch path, a distinct Bash arithmetic injection primitive and a Python bytecode-cache privilege-escalation stage. The original writeups provide enough evidence to plan a faithful reconstruction, while exact browser/Flask pins and resource use remain explicit pre-implementation gates.

**Decision:** retain this document as research material only. Do not begin implementation unless Browsed is explicitly selected after the current standalone reproduction queue progresses.

## 2. Source evidence and facts

### Primary sources

- [Official HTB machine page](https://www.hackthebox.com/machines/browsed) — retired Linux Medium machine; synopsis confirms the extension upload/browser testing service, internal Gitea, localhost Flask application, Bash arithmetic injection and Python bytecode privilege escalation.
- [0xdf — HTB: Browsed](https://0xdf.gitlab.io/2026/03/28/htb-browsed.html) — detailed reconnaissance, Chrome logs, Gitea repository, Flask/routines implementation, Manifest V3 service-worker path and CPython 3.12 bytecode cache chain.
- [Alexander Constantinou — Browsed](https://alexanderconstantinou.uk/blog/posts/htb-browsed.html) — independent writeup corroborating the browser extension SSRF, Bash arithmetic injection and pycache poisoning.
- [KnightSec — Browsed](https://knightsecglobal.com/writeups/browsed-htb) — additional independent chain reference.

### Observed/pinned facts

| Component | Source evidence | Planning status |
|---|---|---|
| OS | Ubuntu 24.04.3 LTS in the SSH session | Confirmed by writeup; exact image digest to choose |
| Public HTTP | Nginx 1.24.0 | Observed |
| SSH | OpenSSH 9.6p1 | Observed |
| Internal source repository | Gitea 1.24.5 | Observed from the web UI asset version |
| Internal Flask app | Bound to 127.0.0.1:5000 | Observed in source excerpt |
| Flask / Werkzeug | Real Flask application and Werkzeug request handling | Exact original package patch versions not confirmed |
| Browser | Chrome for Testing under `/opt/chrome-linux64` | Browser family confirmed; exact build still needs pinning |
| Extension format | ZIP containing Manifest V3 extension files | Confirmed |
| Extension execution | Headless Chrome loads the submitted extension and captures browser logs | Confirmed |
| Privilege escalation | CPython 3.12 `.pyc` cache for `extension_utils.py` | Confirmed; magic number `0x0a0d0dcb` |
| Sudo target | `/opt/extensiontool/extension_tool.py` | Confirmed |
| Writable cache | `/opt/extensiontool/__pycache__` is world-writable | Confirmed |

The full original `MarkdownPreview` repository is visible from the machine's Gitea instance in the writeup, but is not published as an independent public upstream repository. Rebuild the observed Flask routes and Bash script from the published source excerpts, and explicitly document that the application is an independent reconstruction. Do not invent a CVE attribution: the Bash arithmetic issue and pycache permissions are real vulnerable behaviors, not a named CVE claim.

## 3. Intended player path

### Reconnaissance and Web foothold

1. Scan the target and find HTTP and SSH.
2. Browse the extension store, inspect the sample extension ZIPs and upload a normal sample.
3. Inspect the returned browser logs. Discover the `NetworkDelegate::NotifyBeforeURLRequest` entries and the internal Gitea virtual host.
4. Add both required hostnames to the player's hosts file:
   - `browsed.test` — public extension store.
   - `browsedinternals.test` — internal Gitea virtual host.
   Both names resolve to the same target IP. The Challenge must explicitly explain this hosts-file step.
5. Browse Gitea and discover the public `larry/MarkdownPreview` repository. Read `app.py` and `routines.sh`; identify the localhost-only Flask service and the `-eq` arithmetic comparison.
6. Build a second Manifest V3 extension using a background service worker and appropriate `host_permissions`. Its browser-context fetch reaches `http://127.0.0.1:5000`, which is not exposed on the target's public network interface.
7. Use the same extension execution path to reach `/routines/<rid>`. The Bash arithmetic evaluation of the supplied value enables command execution as `larry`.
8. Obtain the User Flag and the SSH private key from the real `larry` account. SSH is a persistence/interaction step for the Linux stage, not a separate privilege boundary.

### Linux privilege escalation

9. Enumerate `sudo -l` and discover the NOPASSWD invocation of `/opt/extensiontool/extension_tool.py`.
10. Run the legitimate tool once so CPython 3.12 creates the genuine `extension_utils.cpython-312.pyc` file.
11. Inspect the real 16-byte timestamp-based `.pyc` header, replace the bytecode in the world-writable `__pycache__`, and invoke the sudo-authorized script again.
12. Prove code execution as UID 0 and obtain the Root Flag.

Do not replace the browser-extension path with a direct HTTP request to Flask. Do not replace Bash arithmetic with `shell=True`, `eval`, a fake command-execution route or an extra test endpoint. Do not replace the bytecode cache issue with a fabricated SUID helper or a different sudo vulnerability.

## 4. Target architecture

One target image, one target instance, several real services:

| Service | Bind / exposure | Responsibility |
|---|---|---|
| Nginx | `0.0.0.0:80` | Public `browsed.test` store and `browsedinternals.test` Gitea virtual host |
| OpenSSH | `0.0.0.0:22` | SSH as `larry` after the Web foothold |
| Gitea 1.24.5 | `127.0.0.1:3000` | Real internal source repository, proxied through Nginx by Host header |
| Flask / Werkzeug | `127.0.0.1:5000` | Real localhost-only MarkdownPreview app and vulnerable routines route |
| Chrome for Testing | Local process, no public listener | Unpacks and runs each submitted extension, captures browser stderr/log output |
| Extension tool | Local filesystem | Real sudo-authorized Python 3.12 tool and imported module used by the pycache stage |

The only public target ports are 22 and 80. Do not expose 3000, 5000 or Chrome DevTools. Chrome's debugging endpoint must bind to loopback only and use a per-run ephemeral port/profile.

Use one container with a small supervisor/process arrangement if that is the simplest reliable fit, consistent with the existing Lab pattern. The browser must run as an unprivileged account; do not run Chrome as root. No `--privileged`, host networking, extra Linux capabilities, host filesystem mounts or Docker socket.

### Browser compatibility gate

This machine depends on loading a real extension into headless Chrome, so browser mode and build branding matter:

- Use unified Headless (`--headless=new`), not the old headless-shell mode. Chrome's official extension E2E guidance states that the new headless mode supports extension testing; the old headless mode does not.
- Chrome 137 removed `--load-extension` from official branded Chrome builds. Chromium and Chrome for Testing retain support. Prefer a pinned Chrome for Testing build to stay close to the source environment, or use the existing Debian Chromium baseline only after the exact Manifest V3 service-worker behavior passes.
- Verify that the uploaded ZIP is actually unpacked, the service worker starts, `host_permissions` allow the internal fetch, the browser log contains the expected internal hostname, and the callback receives the real internal Flask response.
- Do not infer success from a Chrome process starting or from a log string alone.

References: [Chrome Headless mode](https://developer.chrome.com/docs/automation-and-testing/headless), [Chrome extension E2E testing](https://developer.chrome.com/docs/extensions/how-to/test/end-to-end-testing), [Chrome extension service workers](https://developer.chrome.com/docs/extensions/develop/concepts/service-workers/basics), [Chrome 137 `--load-extension` change](https://groups.google.com/a/chromium.org/g/chromium-extensions/c/1-g8EFx2BBY).

## 5. Real application and source layout

Proposed target layout (names may be refined during implementation):

- `/var/www/browsed/` — original-style public extension-store pages, sample ZIPs and upload result page.
- `/opt/extension-runner/` — actual upload/unpack/Chrome invocation and log capture; no fake extension interpreter.
- `/home/larry/markdownPreview/` — Flask app, `routines.sh`, files, logs, backups and data directories.
- Gitea data — SQLite-backed instance with a public `larry/MarkdownPreview` repository containing the reconstructed source files and realistic commit history.
- `/opt/extensiontool/extension_tool.py` and `extension_utils.py` — real Python 3.12 utility scripts; the latter is imported by the sudo target.
- `/opt/extensiontool/__pycache__/` — root-owned, world-writable directory. The source module remains root-owned and not writable by `larry`.
- `/home/larry/user.txt` and `/root/root.txt` — CI-generated, versioned Flags in their natural locations.

The Flask app must preserve the observable routes and behavior from the source references: `/`, `/submit`, `/files`, `/view/<filename>`, and `/routines/<rid>`. The routines script must use the original numeric `[[ "$1" -eq N ]]` comparisons so Bash's arithmetic evaluation is the actual vulnerable behavior.

Gitea should use the observed 1.24.5 release and expose only the public repository needed for source discovery. The repo should contain the real app and routine source, not a README that simply tells the player the exploit.

## 6. Challenge reuse and Flag design

Reuse one target image for these distinct objectives:

| Challenge | Category | Objective | Answers |
|---|---|---|---:|
| Browsed Web | Web Security | Extension-store reconnaissance, browser-context internal fetch, source discovery and Bash arithmetic command injection to the `larry` foothold | 1 (User Flag) |
| Browsed | Linux Privilege Escalation | Complete the Web foothold, use SSH as `larry`, then exploit the real CPython 3.12 bytecode cache through the sudo-authorized tool | 2 (User + Root Flags) |

The focused Web Challenge and integrated Challenge intentionally share the same User Flag. The integrated Challenge adds the Root Flag. **Do not invent a third Web Flag merely to create another stage:** the original foothold already runs as `larry`, and SSH is not a distinct user pivot. A separate Web Flag is only justified if a real source-supported boundary is discovered during reconstruction.

Flag rules:

- CI generates the versioned User and Root Flags and synchronizes the manifest, target image seeds and both Challenge answers.
- User Flag remains `/home/larry/user.txt`, readable by the `larry` user through the original group permissions.
- Root Flag remains `/root/root.txt`, root-only.
- Container startup must not regenerate either Flag. Rebuilding the same release version reuses the manifest values.

## 7. Dedicated CI acceptance

Add `.github/workflows/browsed-e2e.yml` and a temporary independent attacker image. The attacker must run as a non-root UID and must not be included in the target image or published.

Use exactly one clean target and one independent attacker on an internal-only Docker network. The E2E must exercise the public HTTP interface and SSH; no `docker exec`, target filesystem mount, shared Docker socket or direct reading of target Flag files.

Required assertions:

1. Target build, startup, healthcheck and resource limits pass.
2. The attacker uploads a benign sample extension through the real public form; real Chrome starts and processes it.
3. The returned log reveals the internal Gitea virtual host through real browser navigation requests.
4. Gitea responds as version 1.24.5 and exposes the expected public repository; the attacker retrieves its source through HTTP/Git.
5. The attacker uploads a Manifest V3 extension through the same public form. Its real service worker fetches the loopback-only Flask page and sends the response to the attacker's callback.
6. A second extension triggers the real Bash arithmetic injection. The callback proves the command ran as `larry`.
7. The attacker obtains the actual `larry` SSH key through the foothold, logs in through OpenSSH and retrieves the exact User Flag.
8. The attacker performs the actual CPython 3.12 pycache poisoning path, invokes the real sudo-authorized script and proves UID 0 execution. The Root Flag is returned through a callback and compared exactly.
9. The release manifest, image seeds, focused Challenge answer and integrated Challenge answers match exactly.
10. The test is repeatable on two fresh target instances with distinct release versions/Flag sets where the existing release workflow requires it.

Do not make CI pass by checking that a payload string exists, by calling Flask directly from the attacker, by reading Flags with Docker APIs, or by faking the Chrome logs.

## 8. Resource and image-size plan

The existing `htb-headless` target is a useful comparison baseline: 325,828,215 bytes, approximately 278.1 MiB runtime memory and 117 PIDs in its recorded E2E. Browsed adds Gitea and a browser-extension runner, so its image and memory use may be higher.

Initial CI budget: 2 CPUs, 768 MiB target memory, 256 PIDs. Measure actual idle, upload/browser peak and post-browser memory. Aim to stay near the Headless baseline where possible; do not remove the real browser or internal Gitea to hit an arbitrary size target. Use multi-stage builds, pinned binaries/dependencies, no build tools in runtime, clean package caches and a minimal Gitea SQLite setup.

Record the actual image bytes, peak/steady memory and PID count in the README and E2E summary before marking the Lab complete.

## 9. Implementation sequence and stop gates

1. **Source verification:** pin Gitea 1.24.5, Ubuntu 24.04 base, Python 3.12 and the exact Chrome for Testing build. Determine a defensible Flask/Werkzeug/Markdown version set; document any reconstruction-only version.
2. **Browser feasibility spike:** prove Manifest V3 service-worker loading in the intended headless build, localhost fetch from the browser context, log capture and target-to-attacker callback. Measure browser-only memory. Stop if this requires privileged mode, host mounts or public callback services.
3. **Application reconstruction:** build the public extension store and real upload/extract/Chrome runner; add the real internal Gitea and Flask/routines app. Confirm manual player discovery remains natural.
4. **Linux foothold and root path:** configure larry, the SSH key, sudo target and writable pycache. Prove the exact Python 3.12 bytecode behavior before adding Flags.
5. **Versioned Flags and Challenges:** add the User/Root release generator and the focused/integrated Challenge files.
6. **Independent E2E:** add the single-target full-chain attack test and exact Flag comparisons.
7. **Documentation and cleanup:** add `writeup.md`, pin source lock data, remove test-only files from the target image and record resources.
8. **Release:** only after the dedicated E2E and generic image CI pass, merge and let the existing main-branch publishing workflow build/publish. Worker deployment and platform grading are out of scope.

## 10. Open questions that must be resolved before implementation

- Exact Chrome for Testing build used by the source machine; verify a pinned version that still supports `--load-extension`.
- Exact Flask, Werkzeug and Python Markdown patch versions; current public writeups do not establish the original lockfile.
- Exact Gitea 1.24.5 deployment configuration, public repository owner and commit history; reproduce only observed behavior.
- Whether the source browser runner runs one Chrome process per upload or reuses a process; the player-visible logs and extension execution must remain authentic.
- Actual resource cost of Gitea + Chrome + Flask in the one-target image. Measure before deciding whether to reuse the Debian Chromium package or ship the Chrome for Testing archive.

## 11. References

- [HTB Browsed official page](https://www.hackthebox.com/machines/browsed)
- [0xdf full writeup](https://0xdf.gitlab.io/2026/03/28/htb-browsed.html)
- [Alexander Constantinou writeup](https://alexanderconstantinou.uk/blog/posts/htb-browsed.html)
- [KnightSec writeup](https://knightsecglobal.com/writeups/browsed-htb)
- [Chrome Headless documentation](https://developer.chrome.com/docs/automation-and-testing/headless)
- [Chrome extension E2E testing](https://developer.chrome.com/docs/extensions/how-to/test/end-to-end-testing)
- [Chrome extension service-worker documentation](https://developer.chrome.com/docs/extensions/develop/concepts/service-workers/basics)
- [Chrome 137 `--load-extension` change](https://groups.google.com/a/chromium.org/g/chromium-extensions/c/1-g8EFx2BBY)
