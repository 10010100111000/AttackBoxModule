# Environment — Lab Production Plan

**Status:** Next Lab after Race; research/design only, implementation not started.  
**Reference:** HTB Environment (Linux, Medium).  
**Proposed target:** one Debian 12 image, reused by a focused Web Challenge and an integrated Linux Privilege Escalation Challenge.

## 1. Learning objectives and Challenge split

Use one Lab image for two independent objectives. Do not duplicate the Laravel application or create a second runtime.

| Challenge | Category | Tags | Objective | Flags |
|---|---|---|---|---|
| Environment Web | Web Security | Auth Bypass, File Upload | Discover the Laravel app, manipulate the framework environment to reach the pre-production login path, abuse the profile-image upload and obtain PHP execution as www-data | One Web Flag |
| Environment | Linux Privilege Escalation | Credential Access, Sudo | Continue from the Web foothold, inspect the exposed GPG key material, pivot to hish over SSH, and exploit the sudo-preserved BASH_ENV when running systeminfo | User + Root |

The Web Challenge ends at the actual www-data execution boundary. The integrated Challenge keeps the full path through hish and Root. Both use `lab: environment`.

## 2. Reference stack and observed behavior

Public writeups consistently identify the following target stack:

- Debian 12.
- Nginx 1.22.1.
- OpenSSH 9.2p1 (Debian 12 package line).
- PHP 8.2.28.
- Laravel 11.30.0.
- Laravel session cookies and CSRF-protected forms.
- SQLite application database is mentioned in one detailed writeup; verify the actual app schema and PHP PDO requirements before deciding whether SQLite is required in the final runtime.

The public site is themed as an environmental-awareness/mailing-list page. The login portal and profile page are part of the same Laravel application. A useful player path begins with the mailing form and a method-discovery clue, not a pre-announced vulnerable endpoint.

## 3. Reconstructed attack path

### Web path

1. Recon identifies HTTP and SSH. The HTTP service redirects to a virtual host. For TryToPwn, use a reserved training name such as `environment.test`, not the original `.htb` hostname; the Challenge must explain the required `/etc/hosts` mapping.
2. Browse the public mailing-list form and inspect its normal request/response behavior.
3. Discover the login and upload routes through content discovery. A method mismatch on the mailing endpoint returns a verbose Laravel exception, disclosing PHP 8.2.28 and Laravel 11.30.0.
4. Inspect the login request and error behavior to discover the application's preprod-only session bypass.
5. Reproduce CVE-2024-52301 on Laravel 11.30.0. The framework's environment detection can be influenced by crafted request arguments when `register_argc_argv` is enabled. The application contains a preprod branch that creates a session for the privileged Hish account.
6. Use the management profile page's actual image upload. Public writeups describe a GIF89a polyglot and a trailing-dot filename normalization issue that allows a PHP file to be saved and executed from the storage path. Verify the exact route, filename normalization, content-type check, Nginx/PHP handler behavior and resulting www-data context.
7. Read the Web Flag through the actual PHP execution context. Do not fake command execution or add a debug endpoint.

### Linux path

1. From www-data, inspect the exposed Hish home directory. The documented path exposes a GPG key vault and GPG keyring material.
2. Use the real GPG binary and real key material to decrypt the vault. Preserve the original permissions and writable-home behavior that require copying the GPG home to a writable temporary directory.
3. Recover the intended credential and authenticate to SSH as hish.
4. Inspect `sudo -l`. The documented sudo rule preserves `BASH_ENV` and allows `/usr/bin/systeminfo`.
5. Verify that `/usr/bin/systeminfo` is a real Bash-executed script. The Root path must rely on Bash's non-interactive startup behavior with the preserved BASH_ENV, not on a wrapper that simulates the effect.
6. Retrieve Root Flag.

The original writeup notes that the User Flag may already be readable from the www-data foothold because of the permissions on Hish's home directory. Preserve this if confirmed in the reconstructed source; do not artificially hide the file just to force a later stage.

## 4. CVE and upload-attribution rules

### Confirmed: CVE-2024-52301

Laravel 11.30.0 is within the affected range; the fix was released in 11.31.0. The advisory states that when `register_argc_argv` is enabled, a crafted request can influence Laravel's environment detection on non-CLI SAPIs. The application-specific preprod login branch turns that behavior into an authentication bypass.

Reference: [Laravel GHSA-gv7v-rgg6-548h](https://github.com/advisories/GHSA-gv7v-rgg6-548h).

### Upload issue: treat as an application bug until proven otherwise

The detailed public Environment writeups describe the app's own profile-image upload route. The reported behavior is:

- A GIF89a prefix is used to satisfy the image-content check.
- A filename with a trailing dot after the PHP extension passes the extension filter.
- The application normalizes the trailing dot, and Nginx/PHP executes the uploaded file.

This is enough to plan a real custom upload-validation/filename-normalization flaw. It is not enough to assign a CVE.

Do not conflate it with these separate advisories:

- **CVE-2024-21546** is a UniSharp Laravel Filemanager code-injection issue affecting `unisharp/laravel-filemanager` before 2.9.1. No evidence currently proves that Environment uses this package.
- **CVE-2025-27515** is Laravel's wildcard file-validation bypass when validating an array field such as `files.*`, fixed in Laravel 11.44.1. The public Environment upload request shown in writeups uses a single `upload` field, so the match is not established.
- The HTB machine synopsis has been quoted as `CVE-2024-2154`; do not silently correct or reuse that identifier without verifying the original synopsis and target package.

Before implementation, inspect the actual controller/request validation and dependency lock, then decide whether the intended upload path is only the custom trailing-dot/polyglot bug or whether a separate framework/package CVE is genuinely involved.

References: [UniSharp CVE-2024-21546 advisory](https://advisories.gitlab.com/composer/unisharp/laravel-filemanager/CVE-2024-21546/), [Laravel CVE-2025-27515 advisory](https://github.com/laravel/framework/security/advisories/GHSA-78fx-h6xr-vch4).

## 5. Implementation constraints

- Keep the target to one Linux Docker image. Use Debian 12 slim as the starting point and measure actual final size before deciding whether additional packages are justified.
- Preserve the observed Nginx/PHP deployment model; do not replace it with Apache merely for convenience.
- Pin Laravel 11.30.0, PHP 8.2.x and the exact Composer dependency lock. Record the precise versions of any upload-related package after inspecting composer.lock.
- Use production Composer dependencies only. Exclude Composer, build dependencies, test harnesses and attack-client tools from the final runtime image.
- Install only the required PHP extensions. If SQLite is used, include only the PDO SQLite runtime extension and its necessary libraries.
- Keep GPG, OpenSSH, sudo and the actual systeminfo script because they are required by the reference path.
- Use one real Nginx/PHP-FPM app and a real GPG key vault. Do not substitute a fake credential endpoint or a simulated GPG implementation.
- Keep the training hostname under a reserved test domain and explain the hosts-file mapping in each relevant Challenge.
- Use a single multi-stage build and a healthcheck. No Worker deployment or platform scheduling changes are in scope.

## 6. Flag design and CI gates

Generate three distinct static Flags during the versioned CI release:

- Web Flag: readable by the actual www-data execution context after the upload-based PHP RCE.
- User Flag: preserve the original location and permissions if confirmed from the reference behavior.
- Root Flag: `/root/root.txt`, root-only.

The focused Web Challenge receives only the Web Flag answer. The integrated Environment Challenge receives the User and Root answers. The release manifest, image seeds and both Challenge files must be synchronized.

Required CI gates:

1. Build and start the single target image; healthcheck passes.
2. Verify the public site, virtual-host mapping, Laravel version disclosure and normal mailing/login requests.
3. Verify the actual Laravel environment override and preprod authentication branch.
4. Upload the real polyglot/trailing-dot file through the actual profile endpoint and confirm PHP execution as www-data.
5. Read the Web Flag through that execution path.
6. Read/decrypt the real GPG key vault and confirm the credential pivot to hish over SSH.
7. Confirm the exact sudoers environment preservation and exploit the real systeminfo script via BASH_ENV to obtain Root.
8. Confirm all three versioned Flags match the manifest and the two Challenge answer sets.
9. Measure final image size and runtime memory. Do not include CI scripts or temporary attacker files in the image.

## 7. Source references

- [HTB Environment](https://www.hackthebox.com/machines/environment)
- [Ryuki — Environment](https://blog.ryuki.dev/ctf/htb/machines/environment)
- [Axura — HTB Environment](https://4xura.com/writeups-for-ctfs/htb-writeup-environment/)
- [Laravel CVE-2024-52301 advisory](https://github.com/advisories/GHSA-gv7v-rgg6-548h)
- [CVE-2024-21546 — UniSharp Laravel Filemanager](https://advisories.gitlab.com/composer/unisharp/laravel-filemanager/CVE-2024-21546/)
- [CVE-2025-27515 — Laravel wildcard file validation](https://github.com/laravel/framework/security/advisories/GHSA-78fx-h6xr-vch4)
