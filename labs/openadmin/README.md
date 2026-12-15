# OpenAdmin — OpenNetAdmin 18.1.1 → credential pivot → SSH key → sudo nano

**Current release:** 0.1.0, with two distinct versioned Flags intended to be baked into the target image. This is an independent reconstruction of the retired HTB Linux machine, not an official HTB image. Keep it on an isolated training network.

## Intended attack path

1. Discover HTTP/80 and SSH/22. Browse /ona/ and identify OpenNetAdmin **v18.1.1**.
2. The genuine upstream www/winc/tooltips.inc.php defines ws_ping() using shell_exec("ping -n -w 3 -c 3 {$form['ip']}"). Its unauthenticated xajax window_submit route allows a crafted ip value to append shell commands. The resulting shell runs as Apache www-data.
3. Read the real ONA-generated www/local/config/database_settings.inc.php. Its MySQL ona_sys password is reused by Linux SSH account jimmy.
4. From Jimmy, discover the internal Apache virtual host at 127.0.0.1:52846. SSH local forwarding exposes the internal PHP application. Its reconstructed login checks a SHA-512 password hash; Revealed authenticates as Jimmy and the application returns Joanna's encrypted RSA private key.
5. Crack the key passphrase (bloodninjas) and SSH as joanna. The User Flag is readable only by Joanna.
6. sudo -l reveals NOPASSWD: /bin/nano /opt/priv. Use nano's native interactive command prompt to execute as root and retrieve the Root Flag.

## Authentic software and reconstruction boundaries

- Genuine OpenNetAdmin v18.1.1, including its original PHP, xajax library, ws_ping() implementation, schema and CLI installer: https://github.com/opennetadmin/ona/tree/v18.1.1
- Original RCE reference: https://github.com/amriunix/ona-rce
- Public machine references: https://hackindex.io/writeups/openadmin ; https://h4ckron.github.io/htb-writeup-openadmin/ ; https://moisestapia.github.io/htb-writeup-openadmin/
- The ONA database is initialized with its own install/installcli.php; the vulnerable upstream ONA PHP is not replaced by a mock endpoint.
- PHP 7.2 compatibility: upstream ONA's MySQL session handler returns boolean false when a session row is absent. PHP 7.2 treats that as a failed read rather than a new empty session, so the normal admin login appears successful but does not persist across requests. The image build applies a one-line compatibility adjustment: database read errors still return false, while a missing/expired session returns the required empty string. The upstream database-backed handler and login flow remain in use; this is not a replacement authentication/session implementation.
- The retired machine's internal index.php/main.php source was not published. The small internal PHP application is an explicit behavior-based reconstruction of the observed login/hash/private-key flow, not HTB's original source.
- The internal application runs through a dedicated PHP-FPM pool as internalapp, bound only to target loopback TCP/9001. This reconstruction-specific process boundary lets the internal app read Joanna's encrypted private key while the public ONA www-data process cannot read that key, the User Flag, or the internal PHP source. Its session directory is private to internalapp.
- Joanna's home and .ssh directory are traversable by Joanna and the internal app only. user.txt is joanna:joanna 0600; root.txt is root:root 0600.
- The target uses Ubuntu 18.04, PHP 7.2, MySQL 5.7, Apache and OpenSSH. Package fingerprints may differ from the original host. The default ONA DNS domain is openadmin.test; the original .htb hostname is not used.

## Normal application workflow

OpenNetAdmin remains the real upstream network inventory application. The independent acceptance checks the normal standalone admin/admin login, desktop landing page and logout, in addition to the unauthenticated xajax vulnerability. No unrelated marketing pages or fake CRUD endpoints are added.

The internal application is a separate, loopback-only service. Players reach it through the intended SSH local forward; the public website does not link to it.

## Challenge reuse

These three learner Challenges share one Lab image and one runtime:

- OpenAdmin: integrated xajax → database credential reuse → SSH → Joanna → nano Root path.
- Network Diagnostics: focused original ONA xajax command-injection and credential-discovery objective.
- Restricted Editor: focused sudo nano privilege-boundary objective.

The focused Challenges reuse the corresponding User or Root Flag from the integrated Challenge. They do not create separate target images or duplicate the vulnerable application. Each Challenge begins at the same public `http://<TARGET_IP>/ona/` entry and repeats any required earlier stages; no Challenge requires another Challenge's completion record or pre-existing session.

## Versioned Flag lifecycle

- Release manifest: labs/openadmin/flags/releases/0.1.0.json.
- Image seeds: labs/openadmin/flags/user.txt and labs/openadmin/flags/root.txt.
- Challenge answers: the integrated Challenge contains User + Root; the focused Web Challenge reuses User; the focused nano Challenge reuses Root.
- Generate or reuse a release with python3 scripts/generate_openadmin_release.py --version 0.1.0; verify it with python3 scripts/generate_openadmin_release.py --version 0.1.0 --check.
- The Dockerfile copies both Flag seeds into the final image. Entrypoint validates their format, ownership and permissions only. It does not accept or write runtime Flag environment variables.
- A new Flag set requires a new semantic version. Re-running the same version reuses the same immutable manifest. .github/workflows/openadmin-release.yml commits the manifest, image seeds and all three Challenge answers together.
- After merge, the shared lab-images.yml workflow builds and publishes the target image. Only the target image is a deliverable.

## Build and isolated local test

~~~sh
python3 scripts/generate_openadmin_release.py --version 0.1.0 --check
docker build -f labs/openadmin/Dockerfile -t ttp-openadmin:dev labs/openadmin
docker network create --internal openadmin-dev
docker run -d --name openadmin --network openadmin-dev --network-alias openadmin-target ttp-openadmin:dev
docker inspect -f '{{.State.Health.Status}}' openadmin
~~~

Attach an independent test client to openadmin-dev. Do not publish the target to the public Internet. The internal PHP-FPM listener and the internal application are not exposed on the attacker-facing network.

## Automated acceptance

The dedicated openadmin-e2e.yml validates the latest immutable Manifest against both image seeds and all three Challenge answers, builds one target image and a separate UID 65534 attacker, then runs the ordinary ONA workflow and each of the three player-facing Challenges against separate clean targets on an internal-only Docker network. `CHALLENGE_MODE=user` stops after the exact User Flag; `integrated` and `root` both complete the full prerequisite chain and exact Root Flag. The target receives no Flag environment variables.

The target healthcheck runs permission probes under the actual www-data, jimmy, joanna and internalapp identities. It verifies that the public Web identity and Jimmy cannot read Joanna's User Flag, private key or internal PHP source; that the internal application identity can read the key and its own source/session assets; and that Joanna cannot read the Root Flag before escalation. The independent attacker checks the normal ONA admin login/dashboard/logout flow, verifies the internal FPM listener is not network-exposed, and repeats the real network path independently for the integrated, User-focused and Root-focused Challenges. The User-focused run stops immediately after recovering the encrypted Joanna key, authenticating by SSH and retrieving the exact User Flag. The integrated and Root-focused runs continue through native sudo nano command execution as UID 0 and retrieve the exact Root Flag.

Historical audit branch acceptance #62 (Run 49465028403) passed the Flag/Challenge validator, normal ONA login/logout checks and three clean-target runs, but all three previously executed the same full integrated path; it did not stop at the User-only checkpoint. The workflow and attacker now expose `CHALLENGE_MODE` and stop the User-focused run after the User Flag. Corrected independent-mode acceptance #68 (Run 49471029352) passed: the integrated instance completed both Flags, the User-focused instance stopped immediately after the exact User Flag, and the Root-focused instance independently repeated the prerequisites and retrieved the exact Root Flag. All three used separate clean targets. Normal ONA login/logout and loopback-only PHP-FPM checks also passed. The source provenance and known pinning gaps are recorded in `labs/openadmin/source-lock.json`. CI is independent of Worker lifecycle and platform grading.

## Sources

- OpenNetAdmin 18.1.1: https://github.com/opennetadmin/ona/tree/v18.1.1
- Original xajax RCE PoC: https://github.com/amriunix/ona-rce
- https://hackindex.io/writeups/openadmin
- https://h4ckron.github.io/htb-writeup-openadmin/
- https://moisestapia.github.io/htb-writeup-openadmin/
