# Code — internal solution outline

Reference: https://0xdf.gitlab.io/2025/08/02/htb-code.html

**Lab-level internal full-machine research. Not imported as a platform Challenge solution.** The platform separately imports the same-directory official writeup for each of the three Code Challenges.

The real site exposes Python execution through a keyword filter that only examines submitted text. A Python module's runtime globals include the Flask application's imported objects. The normal editor works as an actual service, while the denylist does not constitute a sandbox. The original writeup demonstrates that dynamically obtained module/function names evade textual checks.

The Web runtime operates as `app-production`; the User Flag is a filesystem file under that account's home, intentionally readable by the service process. SQLAlchemy models are backed by an actual SQLite database. The original learning progression next finds a credential verifier in that database and uses an independently configured Linux account. That account may execute the real Backy utility via a sudo wrapper.

Backy accepts JSON describing archive destinations and source directories. The wrapper attempts to strip `../` only once, checks string prefixes, and passes those strings to the backup program. In the original source-backed behavior, a path can be transformed after a non-recursive replacement and later resolve beyond an apparently allowed prefix. This represents a genuine path validation issue; no custom mock backup endpoint is involved.

**Evidence status:** [CI #47000074258](https://github.com/10010100111000/AttackBoxModule/actions/runs/47000074258) passed business, source build, HTTP editor runtime visibility, baked Flag equality, non-root file permissions and a **scoped root-owned canary archive through the actual privileged Backy wrapper**. The test archive contains a deliberately synthetic file; it does not contain or claim retrieval of the real Root Flag. Authentication through the exact independent player route and continuous User/Root Flag extraction remain unverified.
