# HTB Cat — single-target reconstruction

**Status:** initial implementation in progress. The original PHP application files and visual assets are reused from a public source mirror. The target uses one Debian-based container; PHP, SSH, local SMTP, Gitea 1.22.0 and both real Chromium review workflows run inside that one target.

## Preserved attack chain

1. Exposed Git metadata discloses the original PHP application source.
2. The public registration flow stores an unescaped username. The real admin review browser opens the original cat detail page, where the Owner field renders that username without HTML escaping. PHP session cookies remain script-readable.
3. The admin-only acceptance endpoint passes the cat name directly into a SQLite INSERT statement. The real SQLite engine supports the original stacked-query file-write path, which produces a PHP webshell under the Apache document root.
4. The web foothold exposes the real SQLite user table. The rosa hash is crackable and the real OpenSSH service accepts the recovered password.
5. rosa belongs to adm and can read Apache access logs. Axel's original GET-based login flow records the plaintext password in the access log; that credential works for SSH and exposes user.txt.
6. Axel's mailbox points to a private Employee Management repository on a localhost-only Gitea 1.22.0 instance. SMTP on localhost:25 delivers messages to jobert. The real Chromium reviewer opens the submitted repository URL and clicks the repository-description link, exercising CVE-2024-6886 in the actual Gitea binary.
7. The XSS runs in the authenticated Gitea browser context and can read the private repository's index.php. Its Basic Auth password is reused by Linux root.

## Network surface

Only HTTP/80 and SSH/22 are exposed by the target. Gitea binds to 127.0.0.1:3000 and SMTP binds to 127.0.0.1:25. Players must use SSH local forwarding to reach those local services. The website host is cat.trytopwn.test; add the target IP and that hostname to the player's hosts file.

## Fidelity notes

- The original public PHP source, CSS and cat images are retained without replacing its business pages with mock forms.
- The app uses the original /databases/cat.db SQLite location and original MD5 user records.
- The Gitea service is the upstream 1.22.0 binary, not a fake Git UI or a reimplemented CVE.
- The two reviewer workflows use a real headless Chromium browser. The first reviews cat submissions as Axel; the second reviews mail-submitted Gitea repositories as the Gitea administrator.
- The target image is the only deliverable. The CI attacker/browser callback client is temporary and is never published.

## Build

~~~sh
docker build -t ttp-cat:local -f labs/cat/Dockerfile labs/cat
docker run -d --name cat-local -p 127.0.0.1:8080:80 -p 127.0.0.1:2222:22 ttp-cat:local
docker inspect -f '{{.State.Health.Status}}' cat-local
~~~

This README describes the intended chain. No full-chain E2E pass is claimed until the dedicated workflow has exercised each real boundary and retrieved the exact versioned Flags.
