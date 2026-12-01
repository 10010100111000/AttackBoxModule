# Environment — Research Writeup

**Status:** research notes, not a completed player walkthrough. Runtime behavior and the exact original dependency lock still require verification.

## Discovery

The public service exposes a Laravel application. The \`/mailing\` route responds with a method error that leaks a Laravel exception page, including PHP 8.2.28 and Laravel 11.30.0. The public site, login page and management routes are the natural discovery path; the Challenge should not reveal these routes or the vulnerable parameters.

## Login behavior

The login form includes a hidden \`remember\` value set to the literal string \`False\`. The leaked controller snippet initializes \`$keep_loggedin\` only when \`remember\` is exactly \`False\` or \`True\`. A value such as \`on\`, \`1\` or \`true\` leaves the variable undefined and raises an error before the environment check.

Laravel 11.30.0 is affected by CVE-2024-52301 when PHP's \`register_argc_argv\` is enabled. A crafted \`--env=preprod\` query parameter changes the environment used for the request; the application's preprod login branch creates a session for user ID 1 without validating the submitted credentials. For the bypass request, preserve the exact \`remember=False\` form value.

## Upload behavior

The profile page sends a multipart upload to \`POST /upload\`, using the field name \`upload\`. Public evidence attributes the handler to UniSharp Laravel Filemanager and identifies CVE-2024-21546.

The bypass combines three conditions:

1. The uploaded content starts with a valid PNG signature.
2. The multipart file part declares \`Content-Type: image/png\`.
3. The filename is \`shell.php.\`; the vulnerable filename parsing sees an empty extension but retains \`shell.php\` as the basename.

The file is stored as \`storage/app/public/files/shell.php\`, publicly reachable at \`/storage/files/shell.php\`. Apache's MIME handler passes the PHP file to PHP-FPM, resulting in a \`www-data\` foothold.

The exact original UniSharp package version has not yet been verified. Version 2.8.1 is only a candidate affected pin; do not claim it is the original lockfile version without evidence.

## Linux progression

- **Web Flag:** read through the actual PHP execution context as www-data.
- **User Flag:** inspect the world-readable GPG keyring, copy it to a private writable GNUPGHOME, decrypt \`/home/hish/backup/keyvault.gpg\`, recover the reused hish password and log in through SSH.
- **Root Flag:** use hish's sudo permission for \`/usr/bin/systeminfo\` and the preserved \`BASH_ENV\` variable. The target script must be a real Bash script; do not simulate the escalation.

The original \`/home/hish/user.txt\` is reported as \`root:hish 0644\`, so www-data can read it. The agreed TryToPwn version deliberately changes this single Flag to \`hish:hish 0600\` so the full Challenge has a distinct SSH-stage submission. This is an explicit learning-design deviation.

## Sources

- [Foobarto — detailed Environment reconstruction](https://foobarto.me/htb/machines/environment/)
- [Disturbante — raw upload request and foothold notes](https://github.com/Disturbante/HTB-writeups/blob/main/environment.md)
- [UniSharp CVE-2024-21546 advisory](https://github.com/advisories/GHSA-6569-3785-r3v6)
- [Laravel CVE-2024-52301 advisory](https://github.com/advisories/GHSA-gv7v-rgg6-548h)

Do not treat this file as proof that the TryToPwn image has been implemented or tested.
