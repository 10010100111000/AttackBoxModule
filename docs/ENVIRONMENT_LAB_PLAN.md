# Environment — Lab Production Plan

**Status:** Approved next Lab after Race; public-reference research completed, implementation not started. Do not begin image implementation until the upload-validation behavior and exact vulnerable code path are independently reconstructed.  
**Reference:** HTB Environment (Linux, Medium).  
**Proposed target:** one Debian 12 image, reused by a focused Web Challenge and an integrated Linux Privilege Escalation Challenge.

## 1. Learning objectives and Challenge split

Use one Lab image for two independent objectives. Do not duplicate the Laravel application or create a second runtime.

| Challenge | Category | Tags | Objective | Flags |
|---|---|---|---|---|
| Environment Web | Web Security | Auth Bypass, File Upload | Discover the Laravel app, manipulate the framework environment to reach the pre-production login path, abuse the profile-image upload and obtain PHP execution as www-data | One Web Flag |
| Environment | Integrated (Web Security + Linux Privilege Escalation) | Auth Bypass, File Upload, Credential Access, Sudo | Complete the Web foothold, obtain the Web Flag, decrypt the GPG key material, pivot to hish over SSH for the User Flag, then exploit the sudo-preserved BASH_ENV when running systeminfo for the Root Flag | Web + User + Root |

The focused Web Challenge ends at the actual www-data execution boundary and submits only the Web Flag. The integrated Environment Challenge contains the complete progressive path and submits all three Flags in order: Web (www-data foothold), User (SSH as hish), and Root (BASH_ENV privilege escalation). Both Challenges reuse the same single image and use `lab: environment`.

## 2. Reference stack and observed behavior

Public writeups consistently identify the following target stack:

- Debian 12.
- Nginx 1.22.1.
- OpenSSH 9.2p1 (Debian 12 package line).
- PHP 8.2.28.
- Laravel 11.30.0.
- Laravel session cookies and CSRF-protected forms.
- Public request captures show a single multipart field named `upload` for the profile-image endpoint; treat this as writeup evidence, not proof of the original controller implementation.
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

The User Flag is intended to represent the SSH foothold as `hish`, so in our reproduction it will be readable by `hish` after SSH login and not by `www-data`. Public writeups report the original `/home/hish/user.txt` as `root:hish` mode `0644`, which makes it readable from the Web foothold. We will deliberately adjust this one file to `hish:hish` mode `0600` to support the agreed three-stage learning progression. This is an explicit deviation from the original machine's Flag permission, not a claim about the original. Keep the original GPG/SSH and BASH_ENV escalation behavior unchanged.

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

### CVE attribution remains unresolved — do not copy the machine synopsis blindly

The HTB synopsis currently labels the upload issue as **CVE-2024-2154**. That identifier is demonstrably unrelated: the NVD record describes SQL injection in SourceCodester Online Mobile Management Store 1.0, not Laravel or file upload. Treat the HTB synopsis identifier as an apparent typo/misattribution.

IppSec's walkthrough labels the upload stage **CVE-2025-27515** (timestamp 14:30). However, the official Laravel advisory is narrower: it concerns bypassing validation for wildcard-validated array file fields such as `files.*`, and is fixed in Laravel 11.44.1. Public Environment request captures instead show a single multipart field named `upload`, with a filename such as `shell.php.`, an image MIME type, and a GIF header. Independent writeups describe a filename blocklist / trailing-dot normalization sequence. These observations do not currently demonstrate the advisory's vulnerable wildcard-array code path. IppSec's CVE attribution is therefore a lead to investigate, not sufficient evidence to label the reproduced upload bug as CVE-2025-27515.

The strongest public reconstruction currently available is:
- The upload request is `POST /upload` and the multipart field is shown as `upload`.
- The body begins with `GIF87a` or `GIF89a` to satisfy an image-signature check; the part is sent with an image MIME type.
- A filename ending in `.php.` passes the reported extension blocklist and is later normalized to a served `.php` filename under `/storage/files/`.
- The file is then interpreted by the configured PHP handler as `www-data`.

This points toward an application-level mismatch between filename validation and later filename normalization, combined with weak content-type/signature validation. It is not yet a verified root-cause statement: the actual controller, Laravel validation calls, storage operation, normalization code and Nginx/PHP mapping still need to be reconstructed and tested.

Keep these issues distinct:
- **CVE-2024-52301**: confirmed Laravel environment manipulation via `register_argc_argv` and crafted `--env` query arguments; this is the login bypass. Laravel 11.30.0 is affected; 11.31.0 is the fixed release.
- **CVE-2025-27515**: IppSec attributes the upload stage to this CVE, but the public single-field request examples do not establish the required wildcard array validation path. Do not assign it unless the reconstructed code proves that path is present.
- **Trailing-dot / GIF polyglot behavior**: the observed upload technique; provisionally treat it as an application-specific validation/normalization flaw until source-level evidence establishes a framework CVE.
- **CVE-2024-2154**: unrelated SourceCodester Online Mobile Management Store SQL injection; do not use it for this upload.
- **CVE-2024-21546**: UniSharp Laravel Filemanager code injection before 2.9.1; no evidence currently proves that Environment uses this package. Do not add the package or claim this CVE.

Before implementation, inspect the actual request field and multipart structure, route/controller, validation rules, filename normalization, Composer lockfile, storage path and Nginx/PHP handling. Reproduce the same sequence against the pinned app. Attribute a CVE only if the source-level vulnerable code matches the official advisory; otherwise document the weakness as the application's own upload-validation bug.

References: [IppSec walkthrough (upload CVE section at 14:30)](https://www.youtube.com/watch?v=XUEr-CM3Y6Q), [TechnoWiz4rds request capture](https://blog.technowiz4rds.com/posts/environment/), [0xJB upload-path analysis](https://01xjb.github.io/writeups/hackthebox/linux/medium/environment/), [Laravel CVE-2025-27515 advisory](https://github.com/laravel/framework/security/advisories/GHSA-78fx-h6xr-vch4), [Laravel CVE-2024-52301 advisory](https://github.com/advisories/GHSA-gv7v-rgg6-548h), [NVD CVE-2024-2154](https://nvd.nist.gov/vuln/detail/CVE-2024-2154).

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
- User Flag: `/home/hish/user.txt`, owned by `hish:hish` with mode `0600`; readable after SSH login as hish.
- Root Flag: `/root/root.txt`, root-only.

The focused Web Challenge receives only the Web Flag answer. The integrated Environment Challenge receives all three answers in progression order: Web, User, Root. The release manifest, image seeds and both Challenge files must be synchronized.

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
- [IppSec — HTB Environment walkthrough](https://www.youtube.com/watch?v=XUEr-CM3Y6Q)
- [0xJB — Environment writeup](https://01xjb.github.io/writeups/hackthebox/linux/medium/environment/)
- [NVD — CVE-2024-2154 (unrelated SourceCodester SQL injection)](https://nvd.nist.gov/vuln/detail/CVE-2024-2154)
- [Laravel — CVE-2025-27515 wildcard file validation advisory](https://github.com/laravel/framework/security/advisories/GHSA-78fx-h6xr-vch4)
- [Ryuki — Environment](https://blog.ryuki.dev/ctf/htb/machines/environment)
- [Axura — HTB Environment](https://4xura.com/writeups-for-ctfs/htb-writeup-environment/)
- [TechnoWiz4rds — Environment upload request and GIF/trailing-dot behavior](https://blog.technowiz4rds.com/posts/environment/)
- [Laravel CVE-2024-52301 advisory](https://github.com/advisories/GHSA-gv7v-rgg6-548h)
- [CVE-2024-21546 — UniSharp Laravel Filemanager](https://advisories.gitlab.com/composer/unisharp/laravel-filemanager/CVE-2024-21546/)
- [CVE-2025-27515 — Laravel wildcard file validation](https://github.com/laravel/framework/security/advisories/GHSA-78fx-h6xr-vch4)
