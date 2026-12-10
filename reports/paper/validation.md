# Paper — Validation Record

> Internal validation record. Update this file after each meaningful CI or E2E result.

## Latest known evidence

- Commit: ff09411ddc003c664009d3961898adff78c3a715
- Static checks: GitHub Actions run 48533612198 passed. YAML/JSON, Flag/Quiz consistency, challenge secrecy, report placement, Shell syntax and JavaScript syntax all passed.
- Target build and player-path workflow: run 48533612293 was still in the Docker image build step at the last status check. No health, HTTP smoke, SSH User Flag or Polkit Root Flag result is established from that run yet.
- Previous target workflow runs 48526957698 and 48531147900 failed during service health waiting. The available logs showed startup reached PHP-FPM but did not report the subsequent SSH/Apache startup. Commit ff09411 adds the PHP-FPM runtime socket directory and more explicit health/startup diagnostics; this fix remains pending confirmation by the current run.
- No successful complete player-path E2E is established yet. Do not mark Paper complete or merge it until the target workflow verifies every open Flag target.

## Required acceptance

1. Verify the default HTTP response header and WordPress 5.2.3 draft disclosure from an independent client.
2. Register a normal Rocket.Chat account and verify Recyclops help, directory listing and file reads.
3. Verify the bot can read its own configuration but cannot read Dwight's User Flag under the real Unix permission model.
4. Use the discovered credential over SSH as Dwight and retrieve the exact User Flag.
5. From Dwight's unprivileged SSH session, run the upstream Polkit/AccountsService race. The administrator account must not exist before the exploit and must not be provisioned by the image or startup script.
6. Verify the exploit-created account authenticates over SSH, belongs to wheel, obtains UID 0 through the existing sudo policy and reads the exact Root Flag.
7. Compare retrieved Flag values against the version Manifest without printing complete Flags in CI logs.
8. Rerun checks against the final branch head after any code, Challenge or Quiz changes.
