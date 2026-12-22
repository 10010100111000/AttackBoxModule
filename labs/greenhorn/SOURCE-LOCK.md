# GreenHorn source lock

## Scope

- Platform: Hack The Box, retired Linux machine GreenHorn.
- Original release: 2024-07-20.
- Primary reference: https://0xdf.gitlab.io/2024/12/07/htb-greenhorn.html
- Independent references: https://hexandtea.com/greenhorn/ and https://4xura.com/writeups-for-ctfs/htb/htb-writeup-greenhorn/
- This TryToPwn reconstruction intentionally ends at the original Web foothold: PHP code execution as \`www-data\`.
- The original SSH/junior password-reuse, PDF image recovery, Depix, and Root stages are out of scope and are not implemented.

## Pinned components

| Component | Pin | Evidence |
|---|---|---|
| Pluck CMS | 4.7.18, upstream commit \`8611e20344ddc74c12855fd0a61b8000b56496be\` | Original GreenHorn Web application fingerprint and upstream tag. |
| Gitea | 1.21.11 | Original GreenHorn Gitea version from independent machine enumeration; pinned release binary and checksum are verified during image build. |
| Nginx | Ubuntu 22.04 archive package | The original machine used Nginx 1.18.0 on Ubuntu. |
| PHP | Ubuntu 20.04 PHP 7.4 package line | Retains the legacy `each()` and `create_function()` functions used by the upstream Pluck 4.7.18 ZIP extractor; PHP 8 removes them. Exact original PHP patch level is not claimed. |
| Vulnerability | CVE-2023-50564 | Authenticated arbitrary file upload in Pluck CMS 4.7.18 module installation. |

## Original Web path retained

1. The Pluck site is a real upstream 4.7.18 checkout, with the normal public site, two content pages, login page, administrator interface, and installed upstream modules.
2. Gitea is the real 1.21.11 application with a SQLite database and a public \`GreenAdmin/GreenHorn\` repository. It is not a static source browser or mock API.
3. The Gitea repository contains the Pluck source and the actual SHA-512 hash from the original GreenHorn \`data/settings/pass.php\`:
   \`d5443aef1b64544f3685bf112f6c405218c573c7279a831b1fe9612e3a4d770486743c5580556c0d838b51749de15530f87fb793afdcc689b6b39024d7790163\`.
4. The Pluck login code performs the original SHA-512 comparison. The E2E recovers the password from a pinned small SecLists common-password list on the CI runner; the wordlist is not included in the target image.
5. The authenticated module installer uses the upstream ZIP extraction implementation. The uploaded PHP file is then requested through Nginx/PHP-FPM and executes as \`www-data\`.
6. The single Web Flag is stored outside the document root at \`/opt/greenhorn/flags/web.txt\`, owned by \`root:www-data\` with mode \`0640\`. It is retrieved only through the uploaded PHP execution path.

## Deliberate scope boundary

- The target exposes HTTP 80 (Pluck) and HTTP 3000 (Gitea).
- No SSH daemon or port 22 is installed or exposed.
- No \`junior\` account, User Flag, password-reuse stage, OpenVAS PDF, pixelated image, Depix tooling, Root password, or Root Flag is included.
- The image contains no wordlist, exploit script, or prebuilt PHP probe.
- The uploaded module used by E2E is created by the external test client and removed after the Flag is read.

## Validation contract

One external, non-privileged player-path E2E starts from the two Web entry points and completes the whole Web chain in a single target instance:

- normal Pluck pages and Gitea repository are reachable;
- the real raw Pluck password hash is obtained from Gitea;
- SHA-512 is identified and the password is recovered using the runner-only wordlist;
- the recovered password authenticates to the real Pluck admin interface;
- the actual module installer accepts a ZIP containing PHP;
- the uploaded PHP executes through the Web server as \`www-data\`;
- the external player retrieves the exact Web Flag and compares it to the versioned manifest;
- the temporary uploaded module is removed;
- both Web applications remain healthy after a container restart.

No container exec, Docker volume, manifest read from the target, direct database access, SSH, or Root-stage shortcut is used as player-path evidence.
