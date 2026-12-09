# GoodGames Lab (SQLi + Flask/Jinja2 SSTI)

This is a deliberately vulnerable, isolated training lab based on the supplied GoodGames write-up. It reproduces the first part of the chain only:

1. Game Warrior static gaming front end with a login modal.
2. SQL injection in the main-site login query.
3. SQLite `main.user` table containing a weak MD5 password hash.
4. Internal administration host using the open-source Volt Flask/Jinja UI.
5. Administrator profile update that stores a name and later compiles it with `render_template_string`, creating stored Jinja2 SSTI.
6. The web process runs as the unprivileged `augustus` user. There is one `user.txt` flag and no container escape/root flag.

## Important safety notes

- This app intentionally contains SQL injection and server-side template injection with command execution inside the application container.
- Compose binds the service to `127.0.0.1:8080`, not to all public interfaces.
- Do not remove `read_only`, `cap_drop`, `no-new-privileges`, or the non-root runtime user unless you understand the isolation impact.
- Do not mount the Docker socket, host home directory, or host root filesystem.
- Use only in an isolated lab environment. Do not expose it directly to the Internet.

## Normal website functionality

The original Game Warrior HTML/CSS/JS/assets and upstream Volt administration layout are retained. Previously the public **Register** button pointed at the login modal (with no account-creation action), the **Contact** form had no field names or backend and simply reloaded the page, other page headers had inert Login/Register links, the categories search had no behavior, and the ordinary member account page directly advertised the internal administration hostname. These shortcuts made the public site visibly incomplete and supplied unnecessary direction toward the next attack stage.

The new public membership routes `/join` and `/signin` create actual SQLite member records with the app's original MD5 authentication model, reject duplicate emails, retain normal login/logout sessions and make account navigation work across the original Game Warrior pages. `/member/state` is used solely to show the member's own account and logout links in the existing header. The original categories page now filters its already-rendered game cards when a search is submitted. The public Contact form stores ordinary messages in a separate SQLite `contact_requests` table, redirects to an unpredictable private ticket receipt and can display the saved request again. It does not claim to send external email or simulate a support team reply. The member account page offers genuine Games/Community navigation **without directly disclosing the internal admin hostname**; discovery of that vhost remains part of the Lab.

The original Game Warrior homepage's two "Read More" actions and featured article links formerly navigated to `#`. They now link to existing Game Warrior review, category and article pages. The stock `single-blog.html` reader-comment form previously had no field names or submission handler: its form now saves actual comments to a separate SQLite `blog_comments` table and reloads them through a simple first-party JSON endpoint. Reader email addresses are never returned in public comment results, and invalid posts return a real error. The existing category search also accepts article-sidebar searches; unused social/pagination placeholders are visibly inert rather than fake navigation. The Community page's existing selector now filters updates with or without attachments, and the Contact map has a clear fallback when the external map API is unavailable. The first category article links to its implemented detail page. `tests/blog_business.py` verifies these public operations through HTTP before the dedicated Lab attack checks. No extra CMS, mock success handler or external service has been introduced.

The deliberately vulnerable public login SQL interpolation, stored profile Jinja2 rendering on the internal admin host, seeded admin MD5 hash, actual Web Flag and Challenge answers are **unchanged**. An independent HTTP acceptance now validates real member signup/login/logout, duplicate rejection, public account information boundaries and persisted contact receipts, before following the original SQLi → password recovery → SSTI attack path.

## Front-end sources

- Main site: the user-provided Game Warrior HTML template. Its Colorlib attribution comment is retained.
- Admin UI: the open-source AppSeed Flask/Jinja Volt starter, pinned to commit `53c8718aeade16f0058c8bcaac2bc1bee1dbffbf`; the Docker build fetches its original Volt CSS, Bootstrap/Popper assets, and upstream layout templates. Themesberg/AppSeed attribution is retained. See:
  - https://github.com/app-generator/jinja-volt-dashboard
  - https://appseed.gitbook.io/docs/products/jinja-templates/volt-bootstrap-5
  - https://themesberg.com/licensing

The Volt source is fetched during the first Docker build, so the build host needs outbound access to GitHub. No Git client or upstream source checkout is included in the final runtime image.

## Build and run

```bash
docker build -t goodgames-lab -f labs/goodgames/Dockerfile labs/goodgames
docker run -d --name goodgames-lab \
  --read-only --tmpfs /tmp:rw,size=32m \
  --tmpfs /data:rw,uid=1000,gid=1000,mode=0750,size=32m \
  --memory 700m --cpus 2 --pids-limit 160 --cap-drop ALL \
  --security-opt no-new-privileges \
  -p 127.0.0.1:8080:5000 goodgames-lab
docker inspect --format '{{.State.Health.Status}}' goodgames-lab
```

The container listens on port 5000 internally and is published only on the server loopback at `127.0.0.1:8080`. The writable SQLite directory is a container-local tmpfs; removing the container resets the database.

To access from your workstation, create an SSH tunnel:

```bash
ssh -L 8080:127.0.0.1:8080 your-user@your-linux-server
```

On your workstation, add this hosts entry:

```text
127.0.0.1 goodgames.trytopwn.test internal-administration.goodgames.trytopwn.test
```

Then browse:

- http://goodgames.trytopwn.test:8080/
- http://internal-administration.goodgames.trytopwn.test:8080/login

## Seeded lab data

Seeded accounts are created by `app/app.py`. The administrator password is stored as an MD5 digest in SQLite and is deliberately weak so the intended assessment can recover it offline. Do not disclose the plaintext credential in the player-facing challenge.

## Attack path to verify

1. Open the Game Warrior login modal.
2. Capture the POST `/login` request and test the `email` parameter. The server-side SQL query is intentionally concatenated and vulnerable.
3. Enumerate SQLite `main.user` with SQLMap and recover the administrator MD5 hash.
4. Crack the weak hash to recover the reused admin password.
5. Visit the internal administration hostname and sign in.
6. Open User Settings and submit `{{7*7}}`. After redirect, the Username field should display `49`.
7. In the authorized lab only, a Jinja2 SSTI payload can execute commands as the unprivileged `augustus` process inside this container.
8. Read `/home/augustus/user.txt` after obtaining that foothold.

## Flag handling

The initial immutable release `0.1.0` is committed in `flags/releases/0.1.0.json`. Its 80-bit Flag is synchronized with `flags/user.txt` and the Challenge quiz answer. The release workflow `.github/workflows/goodgames-release.yml` can generate another version manually; re-running the same version reuses its Manifest. Dockerfile copies the generated `flags/user.txt` to `/home/augustus/user.txt` and sets owner `augustus:augustus` with mode `0400`.

Rebuild the image after changing the Flag:

```bash
docker build --no-cache -t goodgames-lab -f labs/goodgames/Dockerfile labs/goodgames
```

There is intentionally no `root.txt`: the container escape / host privilege-escalation stage was explicitly excluded from this version.

## Independent exploit and Writeup

- `exploit.py` independently performs the login SQL injection, recovers and cracks the weak MD5 password, authenticates to the internal administration virtual host, verifies stored Jinja2 evaluation, checks command execution as `augustus`, and reads the exact Web Flag.
- `writeup.md` documents the reconnaissance-to-exploitation path.
- `.github/workflows/goodgames-e2e.yml` runs this path from a separate attacker container on an isolated Docker network.

## Health check and logs

```bash
curl -fsS http://127.0.0.1:8080/healthz
docker inspect --format '{{.State.Health.Status}}' goodgames-lab
docker logs --tail=100 goodgames-lab
bash tests/smoke.sh
```

Health endpoint checks both Flask and SQLite. Docker `HEALTHCHECK` marks the container unhealthy if the web app or database is unavailable.

## Reset

```bash
docker rm -f goodgames-lab
```

Rebuild and run the container again using the commands above. The database lives in the container's `/data` tmpfs and is reset when the container is recreated.


### Volt source availability

The original `app-generator/jinja-volt-dashboard` repository became unavailable during audit CI. The source stage now fetches the preserved public fork `Oualidinx/jinja-volt-dashboard` at the same pinned commit `53c8718aeade16f0058c8bcaac2bc1bee1dbffbf` (tree `51f64451a919ae344e2f03c0ec75df16bb6af1f7`). Git verifies the fetched objects, and the build explicitly checks the checked-out commit against the pin. The Volt assets/templates and upstream attribution retain their original version.
