# Environment — Lab Production Plan

**Status:** Implementation and full single-target E2E are complete in PR #105; all six relevant PR workflows passed on final PR commit `12caa05`. The independent non-root attacker completed Laravel preprod login bypass → real UniSharp v2.8.1 upload/PHP execution → Web Flag → GPG vault recovery → SSH as hish/User Flag → sudo-preserved BASH_ENV/Root Flag. Runtime image: 212,852,620 bytes (203.0 MiB); E2E target memory: 65.5 MiB; 66 PIDs. Merged into main; awaiting main-branch image publication. 
**Reference:** HTB Environment (Linux, Medium).  
**Proposed target:** one Debian 12 image, reused by a focused Web Challenge and an integrated Linux Privilege Escalation Challenge.

## 1. Learning objectives and Challenge split

Use one Lab image for two independent objectives. Do not duplicate the Laravel application or create a second runtime.

| Challenge | Category | Tags | Objective | Flags |
|---|---|---|---|---|
| Environment Web | Web Security | Auth Bypass, File Upload | Discover the Laravel app, manipulate the framework environment to reach the pre-production login path, abuse the profile-image upload and obtain PHP execution as www-data | One Web Flag |
| Environment | Linux Privilege Escalation | Auth Bypass, File Upload, Credential Access, Sudo | Complete the Web foothold, obtain the Web Flag, decrypt the GPG key material, pivot to hish over SSH for the User Flag, then exploit the sudo-preserved BASH_ENV when running systeminfo for the Root Flag | Web + User + Root |

The focused Web Challenge ends at the actual www-data execution boundary and submits only the Web Flag. The integrated Environment Challenge contains the complete progressive path and submits all three Flags in order: Web (www-data foothold), User (SSH as hish), and Root (BASH_ENV privilege escalation). Both Challenges reuse the same single image and use `lab: environment`.

## 2. Reference stack and observed behavior

Public writeups consistently identify the following target stack:

- Debian 12.
- Nginx 1.22.1 at the public edge.
- Public writeup evidence indicates an Apache/PHP backend behind Nginx; Apache's PHP handler executes the uploaded file. Reconstruct the exact proxy/backend split rather than replacing it with a single Nginx/PHP-FPM stack.
- OpenSSH 9.2p1 (Debian 12 package line).
- PHP 8.2.28.
- Laravel 11.30.0.
- Laravel session cookies and CSRF-protected forms.
- UniSharp Laravel Filemanager route naming is visible in a leaked route snippet (`unisharp.lfm.upload`). The upload behavior and vulnerable validator match `unisharp/laravel-filemanager` before 2.9.1; pin the real package at v2.8.1 after validating dependency compatibility.
- Public request captures show a single multipart field named `upload` for the profile-image endpoint.
- SQLite application database is mentioned in one detailed writeup; verify the actual app schema and PHP PDO requirements before deciding whether SQLite is required in the final runtime.

The public site is themed as an environmental-awareness/mailing-list page. The login portal and profile page are part of the same Laravel application. A useful player path begins with the mailing form and a method-discovery clue, not a pre-announced vulnerable endpoint.

## 3. Reconstructed attack path

### Web path

1. Recon identifies HTTP and SSH. The HTTP service redirects to a virtual host. For TryToPwn, use a reserved training name such as `environment.test`, not the original `.htb` hostname; the Challenge must explain the required `/etc/hosts` mapping.
2. Browse the public mailing-list form and inspect its normal request/response behavior.
3. Discover the login and upload routes through content discovery. A method mismatch on the mailing endpoint returns a verbose Laravel exception, disclosing PHP 8.2.28 and Laravel 11.30.0.
4. Inspect the login request and error behavior to discover the application's preprod-only session bypass. The `remember` form field must be the literal string `False` or `True`; use `remember=False` for the bypass request, otherwise the controller can fail on an undefined `$keep_loggedin` variable before reaching the preprod branch.
5. Reproduce CVE-2024-52301 on Laravel 11.30.0. The framework's environment detection can be influenced by crafted request arguments when `register_argc_argv` is enabled. The application contains a preprod branch that creates a session for the privileged Hish account.
6. Use the management profile page's UniSharp upload endpoint (`POST /upload`, multipart field `upload`). Reproduce CVE-2024-21546 against the vulnerable Filemanager validator: use a valid PNG/polyglot body that Symfony's `getMimeType()` detects as `image/png`, and submit a filename such as `shell.php.`. The captured multipart part declares `Content-Type: image/png`, but the validator uses server-side MIME detection rather than trusting the client header. The vulnerable filename parser sees an empty extension while retaining `shell.php` as the base name, so the stored file becomes executable `shell.php`. Verify the exact multipart MIME, `getClientOriginalExtension()` result, stored filename, route middleware and Apache/PHP handler behavior.
7. Read the Web Flag through the actual PHP execution context. Do not fake command execution or add a debug endpoint.

### Linux path

1. From www-data, inspect the exposed Hish home directory. The documented path exposes a GPG key vault and GPG keyring material.
2. Use the real GPG binary and real key material to decrypt the vault. Preserve the original permissions and writable-home behavior that require copying the GPG home to a writable temporary directory.
3. Recover the intended credential and authenticate to SSH as hish.
4. Inspect `sudo -l`. The documented sudo rule preserves `BASH_ENV` and allows `/usr/bin/systeminfo`.
5. Verify that `/usr/bin/systeminfo` is a real Bash-executed script. The Root path must rely on Bash's non-interactive startup behavior with the preserved BASH_ENV, not on a wrapper that simulates the effect.
6. Retrieve Root Flag.

The User Flag is intended to represent the SSH foothold as `hish`, so in our reproduction it will be readable by `hish` after SSH login and not by `www-data`. Public writeups report the original `/home/hish/user.txt` as `root:hish` mode `0644`, which makes it readable from the Web foothold. We will deliberately adjust this one file to `hish:hish` mode `0600` to support the agreed three-stage learning progression. This is an explicit deviation from the original machine's Flag permission, not a claim about the original. Keep the original GPG/SSH and BASH_ENV escalation behavior unchanged.

## 4. CVE and upload-attribution rules

### Confirmed: CVE-2024-52301

Laravel 11.30.0 is within the affected range; the fix was released in 11.31.0. The advisory states that when `register_argc_argv` is enabled, a crafted request can influence Laravel's environment detection on non-CLI SAPIs. The application-specific preprod login branch turns that behavior into an authentication bypass.

Reference: [Laravel GHSA-gv7v-rgg6-548h](https://github.com/advisories/GHSA-gv7v-rgg6-548h).

### Upload path: source-verified UniSharp component

The profile-image endpoint is not a hand-written application upload handler. The leaked route name `unisharp.lfm.upload` and the raw request identify the real UniSharp Laravel Filemanager controller. The upload handler delegates to its `LfmUploadValidator` and `LfmPath` implementation.

### Confirmed: CVE-2024-21546 — UniSharp Laravel Filemanager

The upload route is identified in the leaked Laravel route table as `unisharp.lfm.upload`. The actual endpoint is `POST /upload`, with multipart field `upload`. Public reconstructions identify the vulnerable component as UniSharp Laravel Filemanager, affected before 2.9.1. The official advisory and upstream security fix establish the CVE attribution.

The upload bypass combines two relevant validation behaviors; the multipart header below is also present in the captured browser request:

1. **Server-detected MIME:** UniSharp calls Symfony `UploadedFile::getMimeType()`, which detects the actual uploaded content. The body must be a valid PNG/polyglot so finfo identifies it as `image/png`, which is allowed by the package's `file` category. The captured multipart part declares `Content-Type: image/png`, but the validator does not trust that client-supplied header.
2. **Filename parsing:** a filename such as `shell.php.` reaches the vulnerable extension check with an empty `getClientOriginalExtension()` and a basename of `shell.php`; the package stores the resulting executable filename.

The file is stored under `storage/app/public/files/shell.php`, exposed at `/storage/files/shell.php`. Apache `mod_mime` passes the PHP file to PHP-FPM, executing as `www-data`.

The TryToPwn reproduction pins the real UniSharp v2.8.1 package. Its validator and filename parser are exercised by the dedicated E2E: a real multipart PNG/PHP polyglot with a trailing-dot PHP filename is uploaded through the package controller and executed by Apache/PHP. The upstream fix in 2.9.1 adds non-alphanumeric extension validation. The exact package patch installed on the original HTB image remains unconfirmed; describe v2.8.1 as the verified reproduction pin, not as a proven original-image version.

References: [GitHub Advisory GHSA-6569-3785-r3v6](https://github.com/advisories/GHSA-6569-3785-r3v6), [NVD CVE-2024-21546](https://nvd.nist.gov/vuln/detail/CVE-2024-21546), [UniSharp security fix 8170760](https://github.com/UniSharp/laravel-filemanager/commit/8170760c0ae316d77b9363cd4c76ab68d3f63f0b), [Foobarto's detailed Environment reconstruction](https://foobarto.me/htb/machines/environment/), [Disturbante's raw upload request capture](https://github.com/Disturbante/HTB-writeups/blob/main/environment.md).

### CVE-2025-27515 — do not attribute without matching code

IppSec's video labels the upload stage CVE-2025-27515, but the public upload request and the route naming point to UniSharp Laravel Filemanager, and the exact trailing-dot/mimetype behavior is directly covered by CVE-2024-21546. Do not add CVE-2025-27515 to the Challenge unless a separate source-level vulnerable code path is found. It is not needed to explain the reproduced upload exploit.

### Confirmed: CVE-2024-52301 — Laravel environment override

Laravel 11.30.0 is within the affected range; the fix was released in 11.31.0. When `register_argc_argv` is enabled, crafted request arguments can influence Laravel's environment detection. The application-specific `preprod` login branch turns that into authentication bypass. The login controller only initializes `$keep_loggedin` for the literal strings `False` or `True`; use `remember=False` on the bypass request. Values such as `on`, `1` or `true` cause an undefined-variable error before the environment branch.

### Incorrect identifier: CVE-2024-2154

The HTB synopsis labels the upload issue CVE-2024-2154, but that identifier is an unrelated SQL injection in SourceCodester Online Mobile Management Store 1.0. Do not use it for this Lab.

References: [GitHub Advisory GHSA-6569-3785-r3v6](https://github.com/advisories/GHSA-6569-3785-r3v6), [NVD CVE-2024-21546](https://nvd.nist.gov/vuln/detail/CVE-2024-21546), [UniSharp security fix 8170760](https://github.com/UniSharp/laravel-filemanager/commit/8170760c0ae316d77b9363cd4c76ab68d3f63f0b), [UniSharp v2.8.1 upload validator](https://github.com/UniSharp/laravel-filemanager/blob/v2.8.1/src/LfmUploadValidator.php), [IppSec walkthrough](https://www.youtube.com/watch?v=XUEr-CM3Y6Q), [Foobarto detailed Environment reconstruction](https://foobarto.me/htb/machines/environment/).

## 5. Implementation constraints

- Keep the target to one Linux Docker image. Use Debian 12 slim as the starting point and measure actual final size before deciding whether additional packages are justified.
- Preserve the observed Nginx edge and Apache/PHP backend relationship; verify whether PHP runs through mod_php or PHP-FPM before pinning the service layout. Do not simplify the deployment to a single server merely for convenience.
- Install the real `unisharp/laravel-filemanager` v2.8.1 package (or a source-verified affected version) and keep its actual upload route, validation and storage behavior; do not replace it with a fake upload controller.
- Pin Laravel 11.30.0, PHP 8.2.x and the exact Composer dependency lock. Record the precise versions of any upload-related package after inspecting composer.lock.
- Use production Composer dependencies only. Exclude Composer, build dependencies, test harnesses and attack-client tools from the final runtime image.
- Install only the required PHP extensions. If SQLite is used, include only the PDO SQLite runtime extension and its necessary libraries.
- Keep GPG, OpenSSH, sudo and the actual systeminfo script because they are required by the reference path.
- Use one real Nginx/PHP-FPM app and a real GPG key vault. Do not substitute a fake credential endpoint or a simulated GPG implementation.
- Keep the training hostname under a reserved test domain and explain the hosts-file mapping in each relevant Challenge.
- Use a single multi-stage build and a healthcheck. No Worker deployment or platform scheduling changes are in scope.

## 6. Flag design and CI acceptance

Generate three distinct static Flags during the versioned CI release:

- Web Flag: readable by the actual www-data execution context after the upload-based PHP RCE.
- User Flag: `/home/hish/user.txt`, owned by `hish:hish` with mode `0600`; readable after SSH login as hish.
- Root Flag: `/root/root.txt`, root-only.

The focused Web Challenge receives only the Web Flag answer. The integrated Environment Challenge receives all three answers in progression order: Web, User, Root. The release manifest, image seeds and both Challenge files must be synchronized.

**Dedicated full-chain E2E passed** in [run #46680975483](https://github.com/10010100111000/AttackBoxModule/actions/runs/46680975483). It uses one fresh target and a disposable UID 65534 attacker on an internal-only Docker network. It exercises the actual player path through the public HTTP/SSH interfaces and compares all three exact Flags with the release manifest.

Required automated checks:

1. Build the single target image and disposable attacker image; the attacker image is temporary and is never published.
2. Start one clean target; verify Nginx, Apache, PHP-FPM, OpenSSH, healthcheck and expected ports.
3. Verify pinned Laravel/UniSharp packages and the real UniSharp upload parser smoke.
4. Use the real HTTP request to reach the Laravel preprod login branch and authenticated profile page.
5. Upload the real PNG/PHP polyglot through the actual UniSharp controller and prove PHP executes as www-data; compare the exact Web Flag.
6. Read the actual GPG keyring/vault through the Web foothold, decrypt the credential, authenticate to OpenSSH as hish and compare the exact User Flag.
7. Exercise the actual sudoers environment preservation and BASH_ENV behavior through `/usr/bin/systeminfo`; compare the exact Root Flag.
8. Verify the versioned Flag manifest, three image seeds, file ownership/modes and both Challenge answer sets.
9. Record image bytes, target memory and PID count. The successful run measured 212,852,620 image bytes, 65.5 MiB target memory and 66 PIDs.

The CI attacker is not part of the deliverable image. No Worker deployment, platform grading, Docker socket, privileged mode or host filesystem mount is involved.
## 7. Source references

- [HTB Environment](https://www.hackthebox.com/machines/environment)
- [IppSec — HTB Environment walkthrough](https://www.youtube.com/watch?v=XUEr-CM3Y6Q)
- [0xJB — Environment writeup](https://01xjb.github.io/writeups/hackthebox/linux/medium/environment/)
- [NVD — CVE-2024-2154 (unrelated SourceCodester SQL injection)](https://nvd.nist.gov/vuln/detail/CVE-2024-2154)
- [Laravel — CVE-2025-27515 wildcard file validation advisory](https://github.com/laravel/framework/security/advisories/GHSA-78fx-h6xr-vch4)
- [Ryuki — Environment](https://blog.ryuki.dev/ctf/htb/machines/environment)
- [Axura — HTB Environment](https://4xura.com/writeups-for-ctfs/htb-writeup-environment/)
- [Foobarto — Environment controller, three upload filters and Apache/PHP-FPM path](https://foobarto.me/htb/machines/environment/)
- [Laravel CVE-2024-52301 advisory](https://github.com/advisories/GHSA-gv7v-rgg6-548h)
- [CVE-2024-21546 — UniSharp Laravel Filemanager](https://github.com/advisories/GHSA-6569-3785-r3v6)
- [UniSharp Laravel Filemanager v2.8.1 source](https://github.com/UniSharp/laravel-filemanager/tree/v2.8.1)
- [UniSharp security fix 8170760](https://github.com/UniSharp/laravel-filemanager/commit/8170760c0ae316d77b9363cd4c76ab68d3f63f0b)
- [CVE-2025-27515 — Laravel wildcard file validation](https://github.com/laravel/framework/security/advisories/GHSA-78fx-h6xr-vch4)
