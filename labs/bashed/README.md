# Bashed — genuine Arrexel/phpbash and reconstructed development site

Retired HTB Linux machine reconstruction using the original Arrexel/phpbash project under Apache/PHP. This is not an official HTB image. The original public website's private source was not recovered; the public pages are evidence-driven reconstructions, not a claim of pixel-perfect source recovery.

## Public website and discovery surface

The root site now provides a complete small development-blog surface rather than a single generic placeholder:

| Page / route | Purpose |
|---|---|
| `/`, `/index.html` | Development-site homepage and latest PHPBash article |
| `/single.html` | PHPBash project article and discovery context |
| `/about.html` | About page |
| `/contact.html` | Contact form |
| `/php/` | Apache directory index for the PHP contact handler |
| `/php/sendMail.php` | Validated contact submission; POST only |
| `/dev/` | Apache directory index exposing the two original PHPBash distributions |
| `/dev/phpbash.php` | Original Arrexel/phpbash full version |
| `/dev/phpbash.min.php` | Original Arrexel/phpbash minified version |
| `/uploads/` | Upload directory surface |

The homepage links to a PHPBash article describing the project and its public upstream repository. Public pages do not disclose or link to the hidden development directory. The development and PHP directories retain real Apache directory indexing. The distinction follows the [public original-machine writeup](https://0xdf.gitlab.io/2018/04/29/htb-bashed.html), which shows a project article followed by separate directory discovery; this is evidence for the discovery boundary, not a claim that these reconstructed pages are the original HTML.

The contact form validates inputs and stores inquiries in `/var/lib/bashed/contact-messages.jsonl`. It explicitly tells the visitor that messages are stored locally and that external email is not configured; it never reports a sent email.

The site's content, layout and illustrations are an evidence-led reconstruction. The original private site source and exact original theme assets have not been established. Do not describe these files as the original HTB HTML.

## Real components and trust boundaries

- Original Arrexel/phpbash full and minified PHP files, pinned by upstream Git blob hashes:
  - `phpbash.php`: `dd7ff714ad62ddcf2a06a7a44af9c342b7d83552`
  - `phpbash.min.php`: `bca0cff5baf30b801f7bea9655efa07ab68b1902`
- Apache/PHP invokes the original shell_exec() implementation as www-data.
- Native sudoers permits www-data to switch to scriptmanager without a password.
- A real root cron entry executes every Python file in /scripts once per minute.
- /scripts/test.py is owned and writable by scriptmanager; the cron process runs it as root.

## Challenge reuse

The following learner Challenges share this one Lab image and the same runtime environment:

- [Bashed](../../challenges/bashed/Bashed.md): integrated Web foothold and root cron path.
- [Developer Console](../../challenges/bashed-phpbash-webshell/phpbash-webshell.md): focused phpbash discovery and www-data execution.
- [Scheduled Maintenance](../../challenges/bashed-root-cron/root-cron.md): focused scriptmanager/root cron privilege boundary.

The focused Challenges intentionally reuse the corresponding User or Root Flag from the integrated Challenge. They do not create separate Docker images or duplicate the vulnerable application.

## Build

~~~sh
docker build -f labs/bashed/Dockerfile -t ttp-bashed:dev labs/bashed
docker run -d --name bashed --network none --memory 256m --pids-limit 192 ttp-bashed:dev
docker inspect -f '{{.State.Health.Status}}' bashed
~~~

## Flags

User and Root Flags are versioned CI release artifacts baked into the image at /home/arrexel/user.txt and /root/root.txt. The entrypoint only validates their format and sets ownership/permissions; it does not accept Flag environment variables or generate new values. Rebuilding the same version preserves the same pair; a new release version rotates both Flags and synchronizes the three Challenge answers.

## Automated acceptance

The dedicated workflow .github/workflows/bashed-e2e.yml generates or reuses a versioned User/Root Manifest, verifies all three Challenge answer mappings, builds one target image and a separate non-root attacker, then:

1. Checks the public home, article, About and Contact pages.
2. Resolves all visible internal links and static assets.
3. Verifies real Apache indexes for /dev/, /php/ and /uploads/.
4. Confirms both upstream PHPBash distributions are served.
5. Tests contact-form validation and local persistence without claiming external email delivery.
6. Discovers the original phpbash interface over HTTP, proves execution as www-data, pivots to scriptmanager, modifies the actual /scripts/test.py and waits for the real root cron job to run it.

The target receives no Flag environment variables. On main, verified release artifacts are committed automatically; PR runs use a temporary CI version and do not commit. The Lab E2E is separate from Worker lifecycle, platform scheduling and backend grading.
