# Archived ImpressCMS multi-Challenge research (2026-11-26)

> Source: `research/impresscms-composite-xss-sqli-authz` at `782586d272176fbb328dd037c30c1ead5c991ee9` (`docs/WEB_LAB_DESIGN.md`). Preserved as historical research only. In particular, its CI-policy statements, Lab counts and release assumptions are superseded by current main; no affected component or vulnerability has been retested for this archive.

---

## 2026-11-26 — ImpressCMS: one target image, multiple Challenges

ImpressCMS 1.4.2 is being evaluated as **one reusable target template**, not one monolithic Challenge. The same target slug/template should be associated with several independent Challenge records:

1. XSS — Display Name output-context issue (persistence/reflection still to be verified).
2. SQL Injection — \`findusers.php\` groups parameter, initially Boolean-based only.
3. Access Control — token-gated function-level authorization flaw in \`findusers.php\`.
4. Optional composite Challenge — correlate findings and application behavior, only if it adds genuine learning value.

Each Challenge has its own title, Markdown brief, difficulty, hints, answer/Flag stages and learner progress, while all bind to the same target template. Prefer one meaningful Flag per Challenge; use multiple stages only where they add value.

### Platform behavior and caveats

The current AttackBox content model allows each Challenge to bind a target template independently. The target runtime derives the per-user target scope from the target template ID (\`target:<templateId>\`), not the Challenge ID. Therefore multiple Challenges bound to the same template reuse the same per-user target instance. The Challenge stage answers/completions remain Challenge-specific.

This saves image builds and runtime duplication, but means the application state is shared. Ensure solving one Challenge does not alter or remove data needed by another. If a challenge requires a clean state, document reset expectations or design it so the tasks remain independently usable. Do not assume each Challenge gets a fresh container.

The three HackerOne findings remain separate disclosures and do not need to form a linear exploit chain. Audit coexisting vulnerabilities in the selected CMS release before implementation.

CI is limited to image build, container startup, healthcheck and ordinary application functionality. Do not add automated XSS, SQLi, authorization-bypass, exploit-chain or Flag-extraction tests.



The next category after Intense is **XSS**, but the next lab should not be artificially limited to XSS. Research ImpressCMS 1.4.2 as one authentic CMS target with several independently discoverable findings:

| Finding | Public disclosure | Affected component |
|---|---|---|
| Display Name XSS | [HackerOne #1119296](https://hackerone.com/reports/1119296), CVE-2021-28088 | \`modules/content/admin/content.php\` |
| SQL injection through \`groups\` | [HackerOne #1081145](https://hackerone.com/reports/1081145), CVE-2021-26599 | \`include/findusers.php\` |
| Function-level access control flaw | [HackerOne #1081137](https://hackerone.com/reports/1081137), CVE-2021-26598 | \`include/findusers.php\` |

The SQLi and access-control disclosures affect the same \`findusers.php\` feature but are distinct vulnerabilities. The XSS is a separate profile/content path; do not label it stored until persistence is confirmed from the report and source. Do not claim they form a single linear exploit chain unless the original reports and source prove that dependency.

### Important version and scope caveats

- CVE-2021-28088 explicitly identifies ImpressCMS 1.4.2.
- CVE-2021-26598 and CVE-2021-26599 affect versions before 1.4.3, so 1.4.2 is within the affected range.
- Other serious issues also exist in nearby versions, including autologin type confusion, path traversal, administrative code execution and the later \`mimetypeid\` SQLi. Do not accidentally include these as extra objectives. Audit them and decide whether unrelated vulnerable surfaces can be safely excluded or neutralized without breaking the selected original behaviors.
- CVE-2022-26986 is an additional admin-permission SQLi candidate, not part of the initial required scope.

### Research before implementation

1. Pin the exact upstream 1.4.2 source release/commit.
2. Reconstruct the original PHP/MySQL/PHP-extension prerequisites and Docker footprint.
3. Read the three HackerOne reports separately and map each to the exact request, parameter, role, and response behavior.
4. Verify whether Display Name XSS is stored and identify its actual viewing context.
5. Verify how an unauthenticated visitor obtains a valid token for the \`findusers.php\` access-control issue.
6. Verify the \`groups\` SQLi independently and document the real database impact.
8. Choose whether to preserve all three findings in one CMS instance; no forced linear chain and no requirement for a Flag per vulnerability.
9. CI remains limited to build, startup, healthcheck and ordinary CMS functionality. Do not add automated XSS, SQLi, authorization-bypass, exploit-chain or Flag-extraction tests.

### Intended teaching value

This is a cross-category composite lab: students perform normal CMS reconnaissance, discover multiple routes and role boundaries, and understand how XSS, SQL injection and function-level authorization failures can coexist in one real product. The final task can be a single meaningful objective; intermediate discoveries do not need individual Flags.

The candidate is research-only. No Dockerfile, challenge implementation branch, or image release is authorized until source/version, dependency and unrelated-vulnerability scope are reviewed.


### Next execution plan (research only)

1. **Pin upstream source:** locate the exact 1.4.2 release archive/tag/commit; record PHP/MySQL versions, PHP extensions, installer prerequisites and licensing.
2. **Map each disclosure independently:** extract exact file, route, parameter, required role/token, vulnerable code and observable behavior from the original HackerOne report and source. Do not infer stored XSS until persistence is proven.
3. **Audit coexisting vulnerabilities:** inventory all known 1.4.2 issues and identify which could interfere with the three selected exercises. Do not silently modify the vulnerable code being taught.
4. **Check container feasibility:** decide whether PHP and MySQL can run reliably in one lightweight container or whether the original app genuinely requires separate services. Measure rather than assume image size.
5. **Define the target reset contract:** all Challenges use the same \`lab: impresscms\` target template. The current AttackBox runtime scopes a per-user target by target-template ID, so Challenges bound to that template reuse the same running target instance. Their answer stages and completion records remain independent. Confirm stop/start persistence and shared CMS state before writing challenge docs.
6. **Author separate Challenges:** create XSS, SQLi and access-control challenge documents, each with its own difficulty, prompt, hint and one meaningful Flag/answer. Add a composite Challenge only if it offers a genuinely different learning outcome.
7. **Implement after review:** one Docker image and one build. CI checks only image build, startup, health and ordinary CMS functions; no automated exploit or Flag extraction.

**No Docker implementation starts until steps 1–5 are complete and the candidate is approved.**
