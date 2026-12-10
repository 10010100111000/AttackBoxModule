# Paper — Validation Record

> Internal validation record. Update this file after each meaningful CI or E2E result.

## Latest known evidence

- Static checks: GitHub Actions run 48535300261 passed on the preceding code revision. YAML/JSON, Flag/Quiz consistency, challenge secrecy, standalone Challenge scope, report placement, Shell syntax and JavaScript syntax all passed.
- Target run 48533612293 failed during health waiting. Its logs identified the direct cause: the Hubot process exited because the CoffeeScript CLI was missing from the bot dependencies/PATH. The same run showed AccountsService D-Bus activation timing out while trying to reach systemd1, and Rocket.Chat rejected INITIAL_USER=yes because it is parsed as JSON.
- Target run 48535300955 was still building at the last status check and predates the fixes recorded below.
- The current implementation change adds CoffeeScript 1.12.7 and the local node_modules/.bin directory to Hubot's PATH; changes INITIAL_USER to a JSON boolean; configures the real AccountsService D-Bus service for direct activation in this non-systemd container; removes systemd-only PAM/Apache integration; and makes the health check require accounts-daemon. These changes are not verified until a new target build and player-path run passes.
- Static review also found that the current Recyclops file-read smoke requests use over-escaped JSON strings. The file command requests may be rejected before reaching Hubot. This must be corrected and tested before the traversal stage can be considered passed.
- The current workflow supplies the Dwight SSH password from a fixed CI environment value. Static consistency checks confirm that it matches the bot configuration and OS account fixture, but the test does not yet extract the credential from the Recyclops response and pass that recovered value directly into SSH.
- No successful complete player-path E2E is established yet. The Polkit PoC has not passed the final administrator SSH, sudo UID 0 and exact Root Flag checks. Do not mark Paper complete or merge it until the latest target workflow verifies every open Flag target.

## Required acceptance

1. Confirm the default HTTP response header and WordPress 5.2.3 draft disclosure from an independent client.
2. Register a normal Rocket.Chat account and verify Recyclops help, directory listing and file reads.
3. Verify the bot can read its own configuration but cannot read Dwight's User Flag under the real Unix permission model.
4. Use the credential disclosed by the bot over SSH as Dwight and retrieve the exact User Flag.
5. From Dwight's unprivileged SSH session, run the upstream Polkit/AccountsService race. The administrator account must not exist before the exploit and must not be provisioned by the image or startup script.
6. Verify the exploit-created account authenticates over SSH, belongs to wheel, obtains UID 0 through the existing sudo policy and reads the exact Root Flag.
7. Compare retrieved Flag values against the version Manifest without printing complete Flags in CI logs.
8. Rerun checks against the final branch head after any code, Challenge or Quiz changes.
