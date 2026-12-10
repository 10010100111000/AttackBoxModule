> Historical research note: current reconstruction hostnames use `.trytopwn.test`; use `labs/oouch/README.md` and runtime configuration for current setup. Original-domain examples below remain historical evidence.

# Oouch Lab Reconstruction Plan

**Status:** full runtime and three-stage player path are implemented on `lab/htb-oouch`. Dedicated CI Run #85 passed the normal application workflows, OAuth/SSH/D-Bus chain, Flag boundaries, filesystem visibility checks and generated writeup consistency. A follow-up run is recording image size and runtime footprint.
**Selected source:** HTB Oouch (Linux / Hard, released 2020-02-29).
**Primary source:** https://herolab.usd.de/hack-the-box-oouch-writeup/
**Official synopsis:** https://www.hackthebox.com/machines/oouch

## User-approved scope

Reconstruct the complete Oouch learning path, not a Web-only cut-down:
- anonymous FTP discovery;
- Flask consumer application and Django OAuth2 authorization server;
- both OAuth/CSRF trust failures;
- application registration and OAuth token/API access;
- SSH access as qtc;
- uWSGI Unix-socket trust boundary;
- root-owned D-Bus service and command injection;
- Root Flag inside the isolated TryToPwn target.

The target must remain compatible with the current Linux Docker Lab runtime. No Worker host D-Bus socket, Docker socket, privileged container, host mount, or host-root escape is allowed.

## Source-first findings

The original Oouch application source is not available as a public upstream repository in the sources checked so far. The official author writeup is unusually detailed and supplies the original application behavior, key source snippets, process topology, service names, and exploit conditions. Rebuild only the application code that cannot be recovered; use actual upstream Flask, Django OAuth Toolkit, uWSGI, MariaDB/MySQL, vsftpd, Nginx and D-Bus components.

A source-first search for the original hostnames, D-Bus service name, application identifiers and published writeups did not identify a reusable upstream application repository or UI template bundle. No third-party application theme, template pack, image set or static asset bundle is reused; the small Consumer and Authorization pages are purpose-built reconstructions. Major runtime component sources and license identifiers are recorded in `labs/oouch/source-lock.json` and `labs/oouch/THIRD_PARTY_NOTICES.md`.

### Public service surface

The original machine exposes:
- TCP/21: anonymous FTP, custom banner "qtc's development server", read-only project.txt containing "Flask -> Consumer" and "Django -> Authorization Server".
- TCP/22: OpenSSH 7.9p1 on Debian 10.
- TCP/5000: Nginx fronting the Flask consumer.
- TCP/8000: Nginx fronting the Django OAuth2 authorization server.
- Hostnames: consumer.oouch.htb and authorization.oouch.htb.

The original author observed four Docker containers: two application containers and two MySQL database containers. The host ran the root-owned D-Bus service. The original consumer stack had a separate MySQL database.

### Consumer application dependency evidence

A public walkthrough reproduces the original consumer requirements.txt:
- Flask 1.0.2
- Flask-Bootstrap 3.3.7.1
- Flask-Login 0.4.1
- Flask-Migrate 2.5.2
- Flask-SQLAlchemy 2.4.0
- Flask-WTF 0.14.2
- uWSGI 2.0.17.1
- Werkzeug 0.14.1
- requests 2.20.1
- geojson 2.5.0
- jsonschema 2.6.0
- simplejson 3.16.0
- mysqlclient 1.4.4

The public consumer configuration shows:
- MySQL schema Consumer, database user qtc;
- Flask session secret klarabubuklarabubuklarabubuklarabubu;
- uWSGI module oouch:app, running as www-data;
- 10 uWSGI worker processes;
- Unix socket /tmp/uwsgi.socket, world-writable in the original configuration;
- vacuum=true and die-on-term=true.

These are reference facts from the published walkthrough, not proof that the exact original source tree has been recovered. Preserve the published versions where practical; document any unavoidable dependency substitutions.

### Authorization server evidence

The original authorization server is Django with Django OAuth Toolkit. The exact Django and OAuth Toolkit package versions have not yet been confirmed from a primary source. Do not invent them. Pin compatible historical versions during implementation and label those pins as reconstruction choices until verified.

The authorization server stores user profile data including SSH connection details. The public API includes /api/get_user and /api/get_ssh. Application registration is available at /oauth/applications/register/ behind HTTP Basic authentication using the developer credentials exposed through the consumer's administrator documents. The standard /oauth/applications/ listing remains administrator-only.

### Normal consumer business

The Flask consumer should retain the actual user-facing experience:
- register, login and logout;
- profile page and connected OAuth accounts;
- documents page, protected for the local administrator;
- contact form that forwards messages to the administrator;
- OAuth connection and OAuth login flows;
- About and ordinary navigation/content where evidenced by the original screenshots and routes.

The contact form is not a fake XSS page. It has a primitive input filter. Suspicious input triggers an IP-block workflow; ordinary links are queued for the administrator browser to visit. The administrator bot's session context is essential to both OAuth CSRF stages.

## Intended attack path

### 1. Anonymous discovery

FTP anonymous access exposes only project.txt, which identifies the Flask consumer and Django authorization server. The hostnames and two HTTP services are then enumerated.

### 2. Consumer OAuth account-link CSRF

A player registers a normal consumer account and a normal OAuth account. The consumer's account-link callback /oauth/connect/token?code=... accepts a valid authorization code without a CSRF/state binding to the initiating browser session.

The player starts a legitimate connection flow, captures the one-time callback URL, and prevents it from completing for their own account. The URL is then submitted through the contact workflow. The administrator browser visits it while authenticated as local user qtc, linking the administrator's local consumer account to the attacker's OAuth identity. The player can then use the normal OAuth login flow and access the consumer as qtc.

### 3. Administrator documents and OAuth client registration

The protected /documents page exposes:
- dev_access.txt: developer credentials for application registration;
- o_auth_notes.txt: /api/get_user and the fact that /oauth/authorize accepts GET;
- todo.txt: a clue that the administrator's SSH key is exposed through the API.

The player discovers /oauth/applications/register/, authenticates using the developer credentials, and registers a confidential OAuth client with an attacker-controlled redirect URI and authorization-code grant.

### 4. Authorization-server CSRF and SSH key disclosure

The authorization endpoint accepts a GET form of the final authorization request and does not validate its CSRF token. The administrator browser can therefore be induced to authorize the attacker's client while authenticated as qtc. The resulting authorization code is delivered to the player's redirect endpoint.

The player exchanges the code at /oauth/token/, then uses the access token with /api/get_ssh to retrieve the administrator's SSH private key. /api/get_user provides the corresponding account profile. The key grants SSH access as qtc.

### 5. uWSGI Unix-socket boundary

The original host qtc account contains a second private key at ~/.ssh/id_rsa. That key reaches the consumer application container, where the corresponding qtc account can read /code/oouch/routes.py and the Flask configuration. The single-container reconstruction preserves this second trust boundary with the unprivileged qtc-app account and a second SSH daemon bound only to 127.0.0.1:2222.

The consumer uWSGI service runs as www-data and exposes /tmp/uwsgi.socket with mode 0666. The readable Flask source contains the original SECRET_KEY. From the qtc-app shell, the player can use that key to forge the local qtc Flask session and a valid Flask-WTF CSRF token. A raw uWSGI packet then submits a POST to /contact with the forged session cookie, CSRF token, a suspicious textfield value, and a crafted REMOTE_ADDR. The actual Flask contact handler runs as www-data and passes REMOTE_ADDR to the D-Bus Block method.

The original author also documented an unintended uWSGI UWSGI_FILE=exec:// shortcut that can execute commands as www-data directly. Keep it documented as an alternate/unintended route only; the primary reconstruction path is the authenticated /contact request with a forged session and REMOTE_ADDR injection.

### 6. D-Bus command injection

Original D-Bus contract:
- bus name: htb.oouch.Block
- object path: /htb/oouch/Block
- interface: htb.oouch.Block
- method: Block(string)
- root owns the service name;
- www-data is allowed to send to and receive from the service.

The Flask route passes the client address to Block. The root-owned service interpolates that value into a shell command that invokes:
iptables -A PREROUTING -s <client-address> -t mangle -j DROP

Because the address is not safely validated/escaped, a forged REMOTE_ADDR results in command execution as root.

## TryToPwn runtime adaptation

The original machine places the D-Bus daemon and root service on the Docker host, while the consumer container's www-data process can access that host system bus. TryToPwn must not expose its Worker host D-Bus socket to a player-controlled target.

The approved adaptation is:
- run a real private system D-Bus inside the target container;
- run the real root-owned C service inside the same target container;
- retain the original bus name, object path, interface, method, method argument, and shell command semantics;
- keep the Flask app as www-data, and authorize only www-data to call the D-Bus service;
- preserve the world-writable uWSGI socket boundary so the qtc shell can cause the Flask app to make the D-Bus call;
- obtain UID 0 only inside the isolated target container.

This is a documented topology deviation: the final Root Flag is target-container root, not Worker-host root. The original iptables operation may fail under the container's dropped capabilities; the command-injection primitive is still tested using a marker file confined to the disposable target. Do not claim that host firewall rules were changed.

The D-Bus prototype is in research/oouch-dbus-prototype/ and Draft PR #246. Its full engineering acceptance passed on commit b9539b8377f26241ab5105e1d1371f57f31fb572: https://github.com/10010100111000/AttackBoxModule/actions/runs/47685466066. The latest branch head after removing the superseded config file also passed: https://github.com/10010100111000/AttackBoxModule/actions/runs/47685544567. The prototype is not yet the Oouch Lab.

## Single-container service plan

The original has four containers: two application containers and two MySQL containers, plus host-level services. The current Worker contract is a single Docker target image, so the reconstruction uses one multi-stage image and one init/supervisor process:
- vsftpd for anonymous FTP;
- public OpenSSH on TCP/22 for the first qtc account;
- a second OpenSSH daemon bound only to 127.0.0.1:2222 for the consumer-side account;
- Nginx as reverse proxy for both hostnames;
- Flask + uWSGI consumer on loopback;
- Django + uWSGI authorization server on loopback;
- one MariaDB/MySQL process with separate logical schemas and least-privilege DB users for the two apps;
- private system D-Bus daemon;
- root-owned Oouch-compatible D-Bus C service.

The original host SSH account qtc and the consumer-container qtc account cannot be separate Docker namespaces in the current single-image Lab runtime. Preserve the second SSH credential pivot with a distinct unprivileged qtc-app account and a loopback-only SSH daemon. This is a documented user/filesystem boundary adaptation, not a claim that a second container namespace exists. The qtc account's private key for qtc-app remains in its home directory, matching the original discovery path. qtc-app can read the consumer source and its intentionally exposed Flask SECRET_KEY, forge the qtc session, and access the uWSGI socket, but cannot call the D-Bus service directly.

Using one database daemon instead of two database containers is a deployment consolidation, not a claim about the original topology. Keep the application schemas/users separate. If memory/footprint becomes excessive, measure before removing components or changing the database model.

## Challenge and Flag boundaries

The three cumulative Challenges are now created and their answers are synchronized with the immutable 0.1.0 release manifest:
1. **Oouch Web:** exploit the Consumer account-link CSRF, log in as the local qtc Consumer account through the attacker's Authorization identity, and read the administrator Documents Web Flag.
2. **Oouch User:** use the developer application-registration credentials, exploit the Authorization server's GET approval CSRF, exchange the authorization code, retrieve qtc's SSH private key through `/api/get_ssh/`, authenticate over public SSH and read the User Flag.
3. **Oouch Root:** use qtc's second private key to reach the loopback-only qtc-app account, forge the qtc Flask session and CSRF token, submit a raw uWSGI request with a crafted `REMOTE_ADDR`, trigger the private D-Bus command injection, and obtain target-container UID 0.

Challenge files:
- `challenges/oouch-web/Oouch Web.md`
- `challenges/oouch-user/Oouch User.md`
- `challenges/oouch-root/Oouch Root.md`

The master technical writeup is `labs/oouch/writeup.md`; the generated Challenge writeups are checked by `scripts/sync_challenge_writeups.py --check`.

The Web and integrated Challenges may share earlier versioned Flags according to the repository's existing cumulative Challenge model. Do not create artificial Flags for the intermediate uWSGI identity if it is not a separate meaningful trust boundary.

## Reliability and correctness gates

All functional gates below passed in [Oouch Lab acceptance Run #85](https://github.com/10010100111000/AttackBoxModule/actions/runs/47752519387):

- The administrator URL visitor is deterministic and uses separate Consumer and Authorization sessions. The original author's unreliable short timeout is not reproduced.
- OAuth state and CSRF flaws remain in the real application handlers, not hard-coded exploit endpoints.
- One-time authorization codes, redirect URI matching and real token exchange behavior are exercised.
- Normal Consumer and Authorization registration, login, profile update, home/about, contact, access-control and logout flows are exercised.
- The first callback remains unused until the administrator Consumer session visits it; the second authorization callback is delivered to the attacker-controlled redirect sink.
- The OAuth bot cookie/session scope is host-specific; no cross-host session-cookie leakage shortcut is used.
- The exact qtc SSH private key is returned only through the real vulnerable OAuth resource API.
- Both SSH keys authenticate to the expected qtc and qtc-app Unix accounts.
- The uWSGI socket mode, www-data worker identity and raw uWSGI request path are verified.
- The readable Consumer source exposes the Flask secret as intended; the forged session and Flask-WTF CSRF token pass the real handler.
- The D-Bus service is root-owned; www-data can call it; qtc-app cannot call it directly.
- The Root Flag remains root-only. The player-controlled injection copies it to a root-owned temporary file, and the Flag is compared with the release manifest through the SSH path.
- The final target has no host D-Bus socket, Docker socket, host mounts, privileged mode, host networking or NET_ADMIN. The target root boundary is container-local.

The CI harness and README are not baked into the player image. CI copies the harness into the disposable test container only after checking that the player cannot read it or internal service credentials.

## Remaining source questions and measured-runtime follow-up

1. The original Django and Django OAuth Toolkit versions are not confirmed by primary sources. The pinned Django 2.2.28 / Django OAuth Toolkit 1.2.0 pair is explicitly a compatibility reconstruction choice.
2. The original MySQL server version and vsftpd version are not confirmed. The Lab uses the Debian Buster archive packages and records the uncertainty in `source-lock.json`.
3. The original application source and reusable frontend templates/assets were not found in the reviewed public sources. The Lab's application code and templates are original reconstructions; no third-party theme or asset pack is vendored.
4. The original host-level D-Bus integration is documented by the author's writeup. The Lab deliberately replaces it with a private target-local system bus to avoid exposing Worker host interfaces.
5. Run #85 completed functional acceptance. A follow-up CI run records compressed/uncompressed image size, startup time, runtime memory, process count and listeners before the final production handoff.
5. Build and measure the one-container topology before committing to it. Record compressed image size, runtime memory, PIDs, startup time and all exposed/internal listeners.

## References

- Official HTB machine synopsis: https://www.hackthebox.com/machines/oouch
- Original author's full writeup: https://herolab.usd.de/hack-the-box-oouch-writeup/
- Independent walkthrough with original Flask requirements and uWSGI config: https://zweilosec.github.io/posts/oouch/
- Additional walkthrough and original OAuth flows: https://moisestapia.github.io/htb-writeup-oouch/
