# Paper — Validation Record

> Internal validation record. Update this file after each meaningful CI or E2E result.

## Latest known evidence

- Branch head at this report update: 15ad0853f02900d085fe7293e9eacd9d50dd10ba.
- Static checks: GitHub Actions run 48535300261 passed. YAML/JSON, Flag/Quiz consistency, challenge secrecy, standalone Challenge scope, report placement, Shell syntax and JavaScript syntax all passed.
- Target build and player-path workflow: run 48535300955 was still in the Docker image build step at the last status check. Health, HTTP smoke, SSH User Flag and Polkit Root Flag results are not established by that run yet.
- Earlier target workflow runs 48526957698 and 48531147900 failed during service health waiting. Their available logs showed startup reached PHP-FPM but did not report the subsequent SSH/Apache startup. Commit ff09411 adds the PHP-FPM runtime socket directory and explicit startup/health diagnostics; the current target run must confirm whether this resolves the failure.
- Static review found that the current Recyclops file-read smoke requests use over-escaped JSON strings. The file command requests may therefore be rejected before reaching Hubot. This must be corrected and then tested before the traversal stage can be considered passed.
- The current workflow supplies the Dwight SSH password from a fixed CI environment value. Static consistency checks confirm that this matches the bot configuration and OS account fixture, but the test does not yet extract the credential from the Recyclops response and pass that recovered value directly into SSH.
- No successful complete player-path E2E is established yet. The Polkit PoC has not passed the final administrator SSH, sudo UID 0 and exact Root Flag checks. Do not mark Paper complete or merge it until the current target workflow verifies every open Flag target.

## Required acceptance

1. Confirm the default HTTP response header and WordPress 5.2.3 draft disclosure from an independent client.
2. Register a normal Rocket.Chat account and verify Recyclops help, directory listing and file reads.
3. Verify the bot can read its own configuration but cannot read Dwight's User Flag under the real Unix permission model.
4. Use the credential disclosed by the bot over SSH as Dwight and retrieve the exact User Flag.
5. From Dwight's unprivileged SSH session, run the upstream Polkit/AccountsService race. The administrator account must not exist before the exploit and must not be provisioned by the image or startup script.
6. Verify the exploit-created account authenticates over SSH, belongs to wheel, obtains UID 0 through the existing sudo policy and reads the exact Root Flag.
7. Compare retrieved Flag values against the version Manifest without printing complete Flags in CI logs.
8. Rerun checks against the final branch head after any code, Challenge or Quiz changes.
