# HTB Horizontall — single-target reconstruction

**Status:** implementation in progress. The candidate has no existing main Lab, active same-name branch, or open same-name PR. This is a fresh single-machine reconstruction.

## Original machine and evidence-backed path

Horizontall is an HTB Linux / Easy machine released on 2021-08-28. The public service surface is HTTP and SSH. The original HTTP service uses an Nginx front end and a static Vue.js site; its compiled JavaScript reveals a hidden API vhost running Strapi.

The intended path is:

1. Add `horizontall.test` to the AttackBox hosts file and inspect the static site and its JavaScript bundle.
2. Discover `api-prod.horizontall.test` from the bundle and add that second name to hosts. Do not disclose the hidden name in the initial Challenge prompt.
3. Reach the real Strapi `3.0.0-beta.17.4` admin interface. The original version is affected by the password-reset flaw CVE-2019-18818 and the authenticated plugin-install command injection CVE-2019-19609.
4. Obtain the real `strapi` process context. The original User Flag is readable at `/home/developer/user.txt`; this is the User stage. The same application contains a genuine MySQL connection configuration.
5. Discover the Laravel application listening only on `127.0.0.1:8000`. Use a reverse tunnel from the foothold to reach it; do not publish TCP 8000 to the player network.
6. The Laravel debug application uses vulnerable Ignition before 2.5.2. CVE-2021-3129 provides the Root stage.

The exact attack sequence and vulnerable component behavior are supported by the source references in [SOURCE-LOCK.md](SOURCE-LOCK.md). The Laravel application source itself is not claimed to be the original private application; the TryToPwn version will reconstruct its observable debug behavior using the real vulnerable Laravel and Ignition components.

## TryToPwn implementation constraints

- One Linux Docker target image and one runtime container. Nginx, Strapi, MySQL-compatible database, Laravel, OpenSSH and the internal scheduler/processes share one network namespace.
- Expose only the original public TCP services: HTTP 80 and SSH 22. Keep Strapi on loopback TCP 1337, MySQL on loopback TCP 3306 and Laravel on loopback TCP 8000.
- Use fake training domains only: `horizontall.test` and `api-prod.horizontall.test`. Never put the original `.htb` domains into the Challenge.
- The initial Challenge tells the learner to map only `horizontall.test`; the hidden API hostname must be discovered from the JavaScript bundle and then added to hosts.
- Use the actual vulnerable Strapi release and actual Laravel Ignition vulnerability. Do not replace either with a simulated API, custom exploit endpoint or fake debug page.
- Preserve the internal-service boundary: Laravel must not be reachable directly from the player network.
- Two Flag stages only: User and Root. Do not add an artificial intermediate Web Flag.
- Worker deployment and platform grading are out of scope.
- Use multi-stage builds, trim build-only dependencies, add a health check, and record final image size, memory and PIDs. If the old stack makes the image too large, optimize the packaging without silently upgrading or replacing vulnerable components.

## Runtime version targets

| Component | Original evidence / target |
|---|---|
| OS | Ubuntu 18.04 lineage |
| Nginx | 1.14.0 Ubuntu package line |
| OpenSSH | 7.6p1 Ubuntu package line |
| Node.js | 12.22.5 observed in Strapi process environment |
| Strapi | 3.0.0-beta.17.4 |
| Database | MySQL 5.7.35; MariaDB compatibility is a possible documented packaging substitute only if required |
| PHP | 7.4.22 observed by the internal Laravel service |
| Laravel | 8.x; public source reports 8.43.0 |
| Ignition | Must remain below 2.5.2; target 2.5.1 for the CVE-2021-3129 path |

Do not mark any version as verified in the final image until the built container reports it. The precise original Laravel patch and Ignition versions need to be source-locked during implementation.

## Planned Challenges

- **Horizontall — Web foothold / User:** hidden API discovery, Strapi password reset and plugin-install RCE, then read the existing User Flag as the real `strapi` process.
- **Horizontall — Root:** reverse tunnel to the localhost-only Laravel debug service and the real Ignition deserialization/file-write vulnerability.

Both Challenges share one target instance and the same immutable release manifest. The User Flag is reused as a cumulative prerequisite only if the final Challenge format requires it; no duplicate Flag is generated.
