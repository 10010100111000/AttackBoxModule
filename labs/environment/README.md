# Environment Lab

**Status:** Initial Laravel application, target Dockerfile, service configuration and three-Flag Challenge definitions are in place; first image build and runtime verification pending.

This Lab will reproduce the HTB Environment Linux machine as one Debian 12 target image, shared by two AttackBox Challenges:

- `Environment Web` — Web Security, one Web Flag.
- `Environment` — Linux Privilege Escalation, the complete Web → SSH user → Root progression with all three Flags.

The research baseline and source-level decisions are tracked in [source-lock.json](source-lock.json) and [ENVIRONMENT_LAB_PLAN.md](../../docs/ENVIRONMENT_LAB_PLAN.md).

## Reproduction rules

- Keep Laravel 11.30.0 and a vulnerable, source-verified UniSharp Laravel Filemanager release.
- Preserve the actual Nginx edge and Apache/PHP backend relationship; do not replace the upload handler with a mock controller.
- Keep CVE-2024-52301 and CVE-2024-21546 distinct and reproduce each through its real component.
- The original User Flag permission is deliberately adjusted to `hish:hish 0600` so the integrated Challenge has three progressive submissions. This is a documented deviation from the original machine.
- CI verifies image build/startup, health, service availability, component versions, Flag consistency, key paths and sudoers syntax. Full player attack-chain verification is a development activity, not a CI worker.

The Dockerfile is an initial implementation and has not yet passed GitHub Actions build/startup validation. No production image has been published.
