# Conversor — deferred Root stage

**Status: not published / not validated.** The active Docker lab finishes at the Web and SSH/User flags. The former `challenges/linux-privilege-escalation/conversor/Conversor Root.md` is intentionally removed from the active Challenge tree. Its original text and answer remain accessible in Git history (main at 6b6b48b) for a future versioned release.

The original HTB scenario used needrestart v3.7 / CVE-2024-48990. The first Docker E2E could not inspect the sibling Python process because the target lacked `CAP_SYS_PTRACE`; after adding this single capability inside the target's isolated PID namespace, needrestart recognized the process. The first payload was also staged under `/tmp`, which the stock needrestart configuration explicitly blacklists. The corrected test now stages the process and Python `importlib/__init__.py` under `/dev/shm`. The Root stage remains unpublished until the next full E2E passes.

The historical 0.1.0 release manifest and baked Root seed are kept for backward compatibility only; they must not be treated as a published Root quiz. Before restoring the Root Challenge, pass the full player-side E2E with the target runtime capability, then prepare a new release, synchronize the quiz answer, and update the catalog and README. Worker deployment remains outside this change.
