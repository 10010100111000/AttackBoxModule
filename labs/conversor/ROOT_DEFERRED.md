# Conversor — deferred Root stage

**Status: not published / not validated.** The active Docker lab finishes at the Web and SSH/User flags. The former `challenges/linux-privilege-escalation/conversor/Conversor Root.md` is intentionally removed from the active Challenge tree. Its original text and answer remain accessible in Git history (main at 6b6b48b) for a future versioned release.

The original HTB scenario used needrestart v3.7 / CVE-2024-48990. In Docker CI, the privileged process-inspection behavior differs from the original Linux host. The previous full-chain E2E did not retrieve the Root Flag. No special Docker capabilities have been adopted as a production requirement for the current Web/User Lab.

The historical 0.1.0 release manifest and baked Root seed are kept for backward compatibility only; they must not be treated as a published Root quiz. Before restoring the Root Challenge, validate its path with the actual deployment permissions, prepare a new release, synchronize the restored quiz answer, and explicitly update the catalog and README. Worker deployment remains outside this change.
