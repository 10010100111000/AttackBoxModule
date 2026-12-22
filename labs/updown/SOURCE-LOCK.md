# UpDown Source Lock

## Reference identity

- Platform: Hack The Box
- Machine: UpDown
- Difficulty / OS: Medium / Linux
- Official synopsis: https://www.hackthebox.com/machines/updown
- Primary technical cross-check: https://0xdf.gitlab.io/2023/01/21/htb-updown.html
- Independent implementation-path cross-checks:
  - https://yufongg.github.io/posts/UpDown/
  - https://anthares101.com/HackTheBox/UpDown/
  - https://strikoder.com/writeups/updown

The public evidence consistently identifies the original sequence: site-availability application reconnaissance; exposed development source and a protected development endpoint; PHP upload plus local inclusion through the PHAR wrapper; the remaining \`proc_open\` process-creation capability; a SUID Python launcher with an import-path boundary; and sudo-authorized \`easy_install\`.

## Environment and implementation mapping

| Reference fact | Current Lab implementation | Verification |
|---|---|---|
| Ubuntu 20.04 family | \`ubuntu:20.04\` target image | Image build and package inventory |
| Apache 2.4.41 family with PHP | Apache + mod_php 7.4 | HTTP smoke and PHP runtime inspection |
| OpenSSH 8.2p1 family | OpenSSH server | Port 22 health and independent player path |
| Python 2 dependencies | Requests 2.27.1 and setuptools 44.1.1 with Python-2-compatible pinned dependencies installed from PyPI because the focal archive no longer exposes the historical `python-requests` binary package. The sudo command uses the actual setuptools `easy_install` console entry point through a pinned Python 2 launcher. | SUID launcher import, `easy_install --version`, and external PYTHONPATH / sudo E2E |
| Public site-availability checker | Real PHP page using cURL, with locally vendored Bootstrap 4.6.2 presentation assets | Normal URL-check business test and desktop Chromium review |
| Development-only access header | \`Special-Dev: only4dev\` on \`/dev/\` | Header-negative and header-positive HTTP checks |
| PHP upload and page inclusion | Real multipart upload, extension deny-list, PHP include parameter | Source review and external PHAR/LFI E2E |
| \`proc_open\` remains available | PHP runtime disables common command functions but not \`proc_open\` | phpinfo evidence and real process creation |
| SUID Python launcher | Native C launcher owned by \`developer\`, group \`www-data\`, mode 4750; Python 2 script imports \`requests\` | External \`www-data\` → \`developer\` PYTHONPATH test |
| sudo \`easy_install\` | Real Python 2 setuptools \`easy_install\`, exact sudo command path | External \`developer\` → UID 0 E2E |

Exact historical Ubuntu package revisions are not all independently established by public evidence. The build records the actual package versions it installs; this Lab does not claim byte-for-byte recovery of the retired machine's root filesystem.

## Open-source application and frontend assessment

The candidate search included:

- [phpservermon/phpservermon](https://github.com/phpservermon/phpservermon): a complete PHP monitoring dashboard with a database, users, notification channels, history and scheduled checks. It is substantially larger than the original single-request checker and would introduce unrelated authentication, persistence and background-job behavior.
- [truongan/php.server.status](https://github.com/truongan/php.server.status): a small PHP status page, but its primary purpose is reporting the local host's services, resource usage and network statistics rather than accepting an arbitrary remote website URL.
- [Monitorr](https://github.com/Monitorr/Monitorr): a full self-hosted status dashboard with service records, configuration and authentication; not the same application or business flow.

None is a suitable whole-application replacement without changing the reference target's scale or the PHP upload/include path. The implementation therefore reuses the actual public behavior and vulnerable server-side mechanisms as reconstructed from evidence, and uses only Bootstrap 4.6.2 as a vendored MIT-licensed presentation component. The CSS is served locally from the image; no external runtime assets are required.

## Deliberate teaching adaptations

1. **Source acquisition:** the original machine exposed a recoverable \`.git\` directory. This reconstruction replaces Git object/commit-history recovery with a publicly discoverable deployment-source backup archive. The archive contains the actual reconstructed PHP entry point, access-control file, upload handler, admin page and change log. Players must still inspect the source to identify the custom request header, page-selection parameter, extension filtering and include behavior. It is not a static answer page.
2. **No artificial VHost dependency:** the public site and protected development path are reachable through the assigned target IP. The development path is gated by the custom request header; no \`*.htb\` mapping or extra hosts-file entry is required.
3. **Additional Web checkpoint:** the original HTB objectives are User and Root. TryToPwn adds a distinct Web Flag at the real \`www-data\` permission boundary. It is an explicitly added teaching checkpoint, not an original HTB Flag.
4. **Challenge scopes:** the Web Challenge stops at the Web Flag and does not require Linux access. The cumulative Linux privilege-escalation Challenge starts from a fresh target and independently repeats the complete Web foothold before reaching User and Root. Neither Challenge depends on a previous Challenge's runtime state.

## Flag release 1.0.0

- Web: \`/var/lib/siteisup/web.flag\`, readable by \`www-data\` but not exposed through a public route.
- User: \`/home/developer/user.txt\`, owned by \`developer\`.
- Root: \`/root/root.txt\`, readable only by UID 0.

The release Manifest, image seed files and Challenge \`quiz.answer\` values are checked together by the Lab E2E workflow. The Web Flag is a TryToPwn addition; the User and Root targets represent the original machine's privilege objectives.

## Acceptance gates

- Fresh image build, Apache/PHP/SSH startup and Healthcheck.
- Public status-check page, development header boundary, release archive and ordinary admin page.
- Real PHP source inspection, PHAR archive inclusion and \`proc_open\` execution.
- Real external player callbacks for \`www-data\`, \`developer\` and UID 0.
- Exact comparison of all three Flags with the immutable release Manifest.
- Container restart and normal service smoke.
- Image size, steady-state memory and PID measurements.

No successful E2E or GHCR publication is claimed until the corresponding current-branch workflow and main release workflow actually pass.
