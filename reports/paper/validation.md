# Paper — Validation Record

> Internal validation record. Update this file after each meaningful CI or E2E result.

## Latest known evidence

- The last completed target run before the direct-daemon revision failed at the health check. The container build and start succeeded, but AccountsService activation timed out and the D-Bus log showed systemd1 activation attempts. The prior Hubot/CoffeeScript and Rocket.Chat INITIAL_USER fixes were not reached in that run.
- The current revision removes the systemd-specific AccountsService service-file patch. It starts the real packaged PolicyKit daemon and AccountsService daemon directly after system D-Bus, checks that each registers its expected bus name, and confirms AccountsService answers ListCachedUsers.
- The current revision also replaces the fixed CI SSH password shortcut. Recyclops is asked to read its real Hubot configuration, the password is captured into a mode-0600 runner file without printing it, and the same recovered value is used for the Dwight SSH User Flag test and the subsequent Polkit exploit.
- The Recyclops E2E now builds chat JSON with jq for every message, checks the real Hubot package manifest, retrieves the credential from the Hubot .env file, and confirms that Unix permissions deny access to Dwight's private User Flag.
- The full E2E starts from a fresh target. Before the Polkit race it asserts that paperadmin does not exist; it retries the upstream PoC, then verifies that the exploit-created account authenticates over SSH, belongs to wheel, obtains UID 0 through sudo and reads the exact Root Flag.
- New direct-daemon startup and full-path E2E changes have not yet passed their latest CI run. No successful full player-path E2E is established yet. Do not mark Paper complete or merge it until the latest target workflow passes.

## Required acceptance

1. Confirm the default HTTP response header and WordPress 5.2.3 draft disclosure from an independent client.
2. Register a normal Rocket.Chat user and verify Recyclops directory listing and file reads.
3. Verify the bot can read its own configuration but cannot read Dwight's User Flag under the real Unix permission model.
4. Use the credential disclosed by the bot over SSH as Dwight and retrieve the exact User Flag.
5. Confirm PolicyKit and AccountsService are the actual installed CentOS daemons and both own their expected D-Bus names without systemd.
6. From Dwight's unprivileged SSH session, run the upstream Polkit/AccountsService authorization race. The administrator account must not exist before the exploit and must not be provisioned by the image or startup script.
7. Verify the exploit-created account authenticates over SSH, belongs to wheel, obtains UID 0 through the existing sudo policy and reads the exact Root Flag.
8. Compare retrieved Flag values against the version Manifest without printing complete Flags in CI logs.
9. Rerun checks against the final branch head after any code, Challenge or Quiz changes.
