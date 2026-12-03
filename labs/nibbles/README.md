# Nibbles — authentic Nibbleblog 4.0.3

An independent Linux Docker reconstruction based on the retired Hack The Box Nibbles machine. It is not an official HTB image, and the unpublished original home page and `personal.zip` contents are not claimed to have been recovered.

## Real vulnerable components

- Upstream Nibbleblog 4.0.3, pinned to commit `6fe138276e82ed604bb35a960327a4ac0b485097`.
- Original PHP CMS login, XML-backed users/configuration and My Image plugin.
- The original plugin configuration controller uses `move_uploaded_file()` without restricting executable extensions (CVE-2015-6967).
- Apache/PHP runs as the unprivileged `nibbler` account.
- Native sudoers rule permits the user to execute a fixed monitoring script as root; the script itself is user-writable.

The original Nibbleblog source, license and copyright files are retained. The container uses Alpine 3.15 and PHP 7.4 rather than the original Ubuntu 16.04 environment; this OS/PHP difference is intentional and not hidden behind a forged version fingerprint.

Public references:
- [Upstream Nibbleblog commit](https://github.com/dignajar/nibbleblog/commit/6fe138276e82ed604bb35a960327a4ac0b485097)
- [CVE-2015-6967 advisory](https://github.com/advisories/GHSA-jc49-pxch-59wj)
- [Original machine writeup](https://cornfield.sh/htb-nibbles/)

## Web application fidelity

| Layer | Implementation | Provenance |
| --- | --- | --- |
| Public blog frontend | Simpler theme, original server-rendered PHP templates, HTML/CSS and jQuery 2.1.0 | Upstream Nibbleblog commit above; vendor installer selects Simpler |
| Admin frontend | Easy4 templates, original CSS, jQuery and bundled TinyMCE | Same complete upstream tree |
| Backend | Nibbleblog 4.0.3 native PHP CMS, not a Laravel/Express rewrite | Original controllers, models, views and installer |
| Storage | Native XML flat-file data and PHP session state | Real installer and application |
| Server/runtime | Apache, PHP 7.4, Alpine 3.15 | Container adaptation; original machine used Ubuntu |
| Outer homepage | Minimal static Hello world page | Observable reconstruction from public reports |

The original public blog was empty: there were no published articles and the ordinary categories were present. The vendor installer creates the default categories (Uncategorised, Music, Videos), theme and sidebar plugins. Do not populate it with invented articles just to make the original sparse site look busier.

Normal features retained from upstream: blog browsing, category navigation, Atom feed, sitemap, native login/session handling, posts/pages management, comments, categories, themes, plugins and settings. These are genuine application functions, not custom mock routes. The revised healthcheck exercises public landing, blog/category views, theme CSS, bundled jQuery, Atom feed, sitemap and admin login page; authenticated publishing, comments, settings and other admin mutations are retained from source but not newly runtime-verified in this review. The original private site configuration and exact screenshots are not available as source. The installed CMS base URL is `http://nibbles.trytopwn.test/nibbleblog/`, so canonical, Atom feed and sitemap links resolve to the target instead of the player's own loopback interface. Map the public hostname to the target IP in the learner's hosts file.

References: [original root and empty blog](https://0xdf.gitlab.io/2018/06/30/htb-nibbles.html), [independent normal browsing observations](https://jasonlcurby.com/blog/2022/06/19/nibbles-machine-walkthrough-hack-the-box/), [official release archive](https://sourceforge.net/projects/nibbleblog/files/v4.0/).

## Discovery path

1. Inspect the simple home page and its HTML source to discover the CMS directory.
2. Identify the real CMS version from its public README/configuration and inspect the native login.
3. Enter the CMS and investigate the My Image plugin.
4. Exploit the original upload handler to execute PHP as `nibbler`.
5. Inspect the user's archive and the sudo rule for the monitoring script.
6. Modify the user-writable script, run it through the permitted sudo command and obtain root.

## Build and local isolated use

For browser access, add the target IP to the learner's hosts file:

```text
<TARGET_IP> nibbles.trytopwn.test
```


From the repository root:

~~~sh
docker build -f labs/nibbles/Dockerfile -t ttp-nibbles:dev labs/nibbles
docker network create --internal nibbles-lab
docker run -d --name nibbles-target --network nibbles-lab \
  --network-alias nibbles.trytopwn.test \
  --memory 160m --pids-limit 128 \
  -p 127.0.0.1:8080:80 -p 127.0.0.1:2222:22 \
  ttp-nibbles:dev
docker inspect -f '{{.State.Health.Status}}' nibbles-target
~~~

Do not publish the vulnerable services to the public Internet. The target requires no privileged mode, host networking, Docker socket or host filesystem mount.

## Versioned Flags

User and Root Flags are versioned CI release artifacts baked into the image at `/home/nibbler/user.txt` and `/root/root.txt`. The entrypoint only validates their format and sets ownership/permissions; it does not accept Flag environment variables or generate new values. Rebuilding the same version preserves the same pair; a new release version rotates both Flags and synchronizes the integrated Challenge and both focused Challenge answers. Worker does not inject Flags.

## Automated acceptance

Routine PR CI builds and health-checks the target only. The historic E2E workflow is manually invokable, not a required PR check. The following describes the earlier independent E2E evidence, not a new E2E run for the web-fidelity revision.

`.github/workflows/nibbles-e2e.yml` builds the target and a separate non-root HTTP attacker. The attacker uses the real CMS login and plugin upload route, then continues through the PHP execution context to verify the actual nibbler identity, User Flag, sudo permission, UID 0 and Root Flag.

The workflow generates or reuses a versioned User/Root Manifest, verifies all three Challenge answer mappings, bakes the two values into the target image and runs the complete chain once against one clean instance. The target receives no Flag environment variables; PR runs use a temporary CI version and main commits verified release artifacts. The target and attacker share only an internal Docker network.

## Resource profile

The previous image-only CI measured approximately 25 MiB and 17.2 MiB runtime memory with 8 PIDs. The new full-chain workflow records its own image size and per-instance memory after the attack; use those measurements as the current baseline.
