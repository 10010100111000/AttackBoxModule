# Code — internal solution outline

Reference: https://0xdf.gitlab.io/2025/08/02/htb-code.html

**Internal operators only. Not for publishing as learner-facing Challenge text.**

The real site exposes Python execution through a keyword filter that only examines submitted text. A Python module's runtime globals include the Flask application's imported objects. The normal editor works as an actual service, while the denylist does not constitute a sandbox. The original writeup demonstrates that dynamically obtained module/function names evade textual checks.

The Web runtime operates as `app-production`; the User Flag is a filesystem file under that account's home, intentionally readable by the service process. SQLAlchemy models are backed by an actual SQLite database. The original learning progression next finds a credential verifier in that database and uses an independently configured Linux account. That account may execute the real Backy utility via a sudo wrapper.

Backy accepts JSON describing archive destinations and source directories. The wrapper attempts to strip `../` only once, checks string prefixes, and passes those strings to the backup program. In the original source-backed behavior, a path can be transformed after a non-recursive replacement and later resolve beyond an apparently allowed prefix. This represents a genuine path validation issue; no custom mock backup endpoint is involved.

**Evidence status:** only source and independent reconstruction are committed so far. The automated business check and source build must pass before the Lab is merged. Do not claim the full Stage E2E has run.
