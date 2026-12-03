# Cat acceptance tests

The dedicated workflow builds and starts exactly one target container, then verifies the complete player path from an isolated non-root client.

The accepted end-to-end path is:

1. Register, log in and submit a cat through the original PHP routes.
2. Trigger the real administrator Chromium review and recover the PHP session through the stored XSS.
3. Use the original SQLite stacked-query path to write and execute the PHP shell; verify the Web Flag.
4. Recover Rosa's original database credential, authenticate over SSH, read Apache logs, recover Axel's password and verify the User Flag.
5. Use Axel's SSH local forwarding to reach loopback-only Gitea and SMTP; submit a repository for Jobert to review.
6. Trigger the real Gitea 1.22.0 CVE-2024-6886 browser XSS, read the private Employee Management source and verify the root password reuse and Root Flag.

The test compares all three retrieved Flags against the immutable release manifest. The temporary attacker image and target container are removed after the run; only the target image is a release artifact.

Latest full-chain acceptance: https://github.com/10010100111000/AttackBoxModule/actions/runs/47200289307
