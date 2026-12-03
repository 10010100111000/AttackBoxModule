# Code — internal solution outline

Reference: https://0xdf.gitlab.io/2025/08/02/htb-code.html

**Lab-level internal full-machine research. Not imported as a platform Challenge solution.** The platform separately imports the same-directory official writeup for each of the three Code Challenges.

The real site exposes Python execution through a keyword filter that only examines submitted text. A Python module's runtime globals include the Flask application's imported objects. The normal editor works as an actual service, while the denylist does not constitute a sandbox. The original writeup demonstrates that dynamically obtained module/function names evade textual checks.

The Web runtime operates as `app-production`; the User Flag is a filesystem file under that account's home, intentionally readable by the service process. SQLAlchemy models are backed by an actual SQLite database. The original learning progression next finds a credential verifier in that database and uses an independently configured Linux account. That account may execute the real Backy utility via a sudo wrapper.

Backy accepts JSON describing archive destinations and source directories. The wrapper attempts to strip `../` only once, checks string prefixes, and passes those strings to the backup program. In the original source-backed behavior, a path can be transformed after a non-recursive replacement and later resolve beyond an apparently allowed prefix. This represents a genuine path validation issue; no custom mock backup endpoint is involved.

**Evidence status:** [complete independent Code E2E #47004725557](https://github.com/10010100111000/AttackBoxModule/actions/runs/47004725557) succeeded in a fresh single-container target: actual User Flag via public HTTP editor, actual local verifier from SQLite application context, bounded verifier-to-password matching, real SSH login as martin, sudo Go Backy archive of root-owned files, and actual Root Flag recovery by the independent SFTP client. Both Flag values matched the immutable release Manifest. The earlier [controlled fixture check #47000074258](https://github.com/10010100111000/AttackBoxModule/actions/runs/47000074258) and normal business acceptance remain separate. Full E2E script: `labs/code/tests/e2e.py`; workflow: `.github/workflows/code-e2e.yml`.
