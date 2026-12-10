# Player-facing Challenge content review

**Date:** 2026-12-10  
**Scope:** Targeted review of the player-facing Challenge bodies and Quiz prompts for CodePartTwo, Facts, Principal, Titanic, Yummy, Crossfit, OverGraph, Artificial, Environment, Race, HackNet, Outbound, Delivery, Guardian and VariaType. This checks disclosure level and stage clarity; it does not claim that every Lab's runtime pages or original-machine rabbit holes have been fully re-audited.

## Review rules

1. Challenge descriptions provide a credible business context and a clear outcome, not an exploit recipe.
2. Do not disclose hidden routes, exact parameters, file paths, credential sources, usernames, payloads, commands, bypass conditions or the complete order of exploitation steps.
3. `quiz.hint` is optional and should provide a light directional nudge toward a business area, evidence source or concept. Preserve useful existing hints and rewrite overly specific ones; do not remove hints solely to avoid spoilers.
4. Canonical broad vulnerability Tags may be public because they are learning filters. Examples include SQLi, JWT, Path Traversal, Mass Assignment and Sandbox Escape. A Tag must not encode a specific payload or bypass condition.
5. Web Security Challenges should stop at a Web/application/data-access objective. SSH footholds and host privilege escalation belong in Linux Fundamentals and Linux Privilege Escalation Challenges, respectively. A Lab may provide several progressive Challenges over the same target and reuse earlier Flags.
6. Detailed exploit instructions remain in the generated official Writeup, not the player-facing Challenge body or Quiz prompt.
7. Existing Quiz titles and answer values were preserved during this review. Quiz titles are stage identities and must not be changed until learner-history compatibility is confirmed.
8. Use TryToPwn-owned branding and `.trytopwn.test` hostnames. Do not include third-party training-platform branding, machine pages or walkthrough references in Lab content.

## Findings and changes

| Lab | Previous issue | Review decision |
|---|---|---|
| CodePartTwo | The Web Challenge was valid, but its Tags described implementation technology rather than the tested weakness. | Kept it as a Web Security Challenge and normalized its Tag to Sandbox Escape. The player-facing copy remains focused on the online workspace and its security review. |
| Facts | The Web Challenge also required the SSH User stage; the Linux Challenge exposed the Facter tool and its extension mechanism in player-facing text. | Added a Web-only CMS Challenge. The existing Web-to-User Challenge is now Linux Fundamentals, and the full chain remains Linux Privilege Escalation. Prompts were generalized. The existing Quiz titles that name the internal Bucket, SSH identity and Facter extension remain unchanged for learner-history safety. |
| Principal | The Root prompt explicitly described SSH User CA certificate signing; Tags named JWE and Certificate Authority. The User prompt exposed the credential source and account name. | Kept the three progressive scopes as Web Security, Linux Fundamentals and Linux Privilege Escalation. Removed implementation-specific Tags and rewrote the prompts to describe the expected result rather than the exploitation method. |
| Titanic | The Web Challenge included the SSH User Flag and exposed password-cracking, credential-reuse and SSH steps. The Root Challenge named the shared-library technique. | Added a Web-only Archive + Gitea Challenge. The existing Web-to-User Challenge is now Linux Fundamentals, while the full four-Flag path remains Linux Privilege Escalation. Removed the exact root technique from Tags and generalized the prompts. |
| Yummy | One Web Security Challenge contained Web, MySQL, SSH User and Root objectives. Its Quiz prompts disclosed calendar export, SQL injection, database file writes, Mercurial, SSH and sudo rsync. | Added a Web-only Challenge for the Web and database stages. The existing cumulative four-Flag Challenge is now Linux Privilege Escalation. Rewrote player-facing copy and prompts without changing Flag answers. |
| Crossfit | The three-stage chain was already separated into Web Security, Linux Fundamentals and Linux Privilege Escalation. The player-facing text describes the business context and outcomes without exposing the concrete exploit sequence. | Reviewed all three Challenge bodies and Quiz prompts. Kept only broad canonical tags such as XSS, CORS, CSRF, Command Injection, Cron, FTP and SSH; no payload, exact route, credential source or exploitation sequence is disclosed. |
| OverGraph | The four progressive Challenges name broad topics such as NoSQLi, Authentication Bypass, IDOR, Open Redirect, XSS, CSRF, SSRF and Memory Corruption. | Reviewed all four Challenge bodies and cumulative Quiz prompts. The tags remain broad learning filters; the prompts describe business records and target outcomes without revealing the internal endpoint, payload or chain order. |
| Artificial | The six-stage cumulative Quiz prompts named the session key, SQLite record, backup authentication material and snapshot configuration. | Generalized the player-facing prompts to stage objectives and added short directional hints about normal model workflows, application data, host identity and maintenance boundaries. Existing Quiz titles and Flag answers remain unchanged for stage-identity compatibility. |
| Environment | Quiz prompts and hints named the exact Laravel behavior, upload component, GPG key material and BASH_ENV execution detail. | Generalized the prompts and rewrote the hints as progressive investigation nudges. Hints remain present; they point to account workflows, host identity and privileged maintenance without giving the exact mechanism. |
| Race | Quiz prompts and hints exposed Grav, process-list discovery, account recovery, TOCTOU and named-pipe details. | Rewrote prompts around the application-to-host and host-maintenance objectives. Kept concise hints about related services/accounts and the check/use boundary rather than deleting hints. |
| HackNet | The existing HackNet Social Challenge combined the Web Flag and initial Linux User Flag under Web Security, mixing an application objective with an SSH foothold. | Preserved the existing HackNet Social slug, Quiz titles and Flag answers but reclassified it as Linux Fundamentals; added a new Web-only Community Portal Challenge with only the Web Flag; retained the five-stage cumulative Challenge. Added directional hints and normalized the framework-specific tag to broad SSTI. |
| Outbound | The player-facing copy disclosed the initial Webmail password and pointed directly to Jacob's mailbox and migration message. | Removed the embedded password and mailbox-specific route hints. Prompts now identify the mail, ordinary-user and administrator objectives without revealing credentials or the sequence. |
| Guardian | The cumulative seven-Flag Challenge used generic “University Record” titles, generic one-line prompts and no directional Quiz hints. Its broad Web/Linux/University Tags did not describe the assessed security areas. | Kept the published Quiz titles and all seven Flag answers for learner-history compatibility; clarified each prompt to identify its business/identity stage, added concise directional hints without routes, credentials, payloads or commands, and normalized Tags to broad IDOR, Stored XSS, CSRF, File Inclusion, Password Cracking, SSH and Sudo categories. |
| Delivery | The cumulative Linux Challenge's first Quiz answer is the Web Flag, but its legacy title says “system administrator”. | Clarified the prompt as the Delivery Web business stage while preserving the published Quiz title as a stage-identity compatibility safeguard. This title remains a known metadata mismatch until learner-history compatibility can be checked. |
| VariaType | The cumulative Challenge mixed the public Web foothold with operator and Root Flags under Web Security; it had no directional hints and omitted SSH from access requirements. | Added a Web-only 「字体交付」 Challenge with a no-Flag question confirming the PHP-FPM execution identity. Reclassified the cumulative 「VariaType」 Challenge as Linux Privilege Escalation, preserved its two published Flag Quiz titles, order and answers, and added directional hints. The new runtime-hardening and browser acceptance revision remains pending CI; this content review does not claim runtime acceptance. |

## Compatibility and evidence

- Existing Flag values, Quiz answer values and existing Quiz titles were not changed. VariaType's two published Flag titles and answers remain stable; its new Web-only no-Flag question uses a new Challenge slug.
- New Web-only Challenges reuse the already verified Web/application Flags; they do not create new Flags or a second target.
- The existing cumulative Challenges remain available and retain their original stage sequence.
- The new Challenge Writeups are generated from the Lab master Writeups through `scripts/sync_challenge_writeups.py`. The Writeups intentionally retain the complete technical route; they are not player-facing hints.
- Challenge filenames use compact, non-spoiling names except where a release-verification script intentionally requires a legacy filename. Existing Challenge slugs remain stable.
- Facts retains three legacy knowledge-question titles that name the internal Bucket, SSH identity and Facter extension. Their prompts are now less leading, but the titles are intentionally unchanged until learner progress can be checked. If no learner records exist, these titles are candidates for a later compatibility-safe cleanup.

## Final classification

- **Web Security:** CodePartTwo Web, Facts CMS-only, Principal JWT, Titanic Archive, Titanic Archive + Gitea, Yummy Web + MySQL, Crossfit Web, OverGraph Account Registration, OverGraph Operations Review, OverGraph Media Processing, HackNet Community Portal, VariaType Web (字体交付).
- **Linux Fundamentals:** Facts Web-to-User, Principal User, Titanic Developer User, HackNet Social (Web Flag reused, then ordinary Linux User Flag).
- **Linux Privilege Escalation:** Facts full chain, Principal Root, Titanic full chain, Yummy full chain, Crossfit Root, OverGraph System Integrity, HackNet From Mikey to Root, VariaType cumulative (Web foothold → Steve → Root).

This review separates Web skill assessment from later host access while preserving cumulative learning paths and Flag reuse.


## Hint policy clarification

Quiz hints are not exploit writeups and should not be removed simply because they mention where to look next. Keep them short and useful: point toward a relevant business workflow, type of evidence, or general security concept. If a hint gives away an exact route, parameter, payload, command, credential, file path, bypass detail, or complete attack sequence, rewrite it at a higher level rather than deleting the hint field. This distinction applies to the wider legacy-Lab review as well as new Challenges.

## Legacy main readiness follow-up

The follow-up in [Main release readiness review](MAIN_RELEASE_READINESS_REVIEW.md) includes a static inventory of all 70 Lab directories and 185 associated player-facing Challenge files. Four Gavel Challenges, six Era Challenges, Trick File Disclosure, Validation, Nocturnal ISPConfig and Forge SSH Foothold had concrete routes, parameters, credential relationships, paths or complete exploitation sequences in their copy. Their summaries, bodies, prompts and directional hints were rewritten. Existing Quiz titles, answer values, kinds, match modes and Lab bindings were compared and preserved. Gavel's legacy titles remain a known compatibility-bound disclosure.

Cursed Stale Policy's CSP editor sample reporting URL now uses the reserved `example.test` namespace instead of an external HTB reporting host. This is sample input, not a new report-collection endpoint. No target-side vulnerability, authentication, Flag, seed or release generator was changed. Curriculum and JavaScript syntax checks passed. Existing legacy Writeup synchronization limitations and remaining hostname/runtime/source-fidelity checks are documented in the follow-up report. This does not mark all Labs runtime-reviewed or ready for release.


## Exploration follow-up: Union and legacy hints

Nine additional Challenge files retain their published identities and answers while rewriting hints that named specific URL argument handling, project metadata, diagnostic input conversion, traffic credential sources, privileged execution environment details, maintenance-tool versions or ticket-expression processing. This batch covers Down (two files), Inject, Cap, Photobomb, Conversor, Pebbles, BountyHunter and Nibbles. Hints remain present and refer to business behavior, account relationships and maintenance boundaries.

Union's public website now includes Rules, Schedule and Updates navigation. These are modest event-business extensions inferred from the existing qualifier website, not verified original-machine pages. Existing vulnerability and Flag behavior is checked separately from normal navigation. See the release-readiness follow-up report for execution evidence.
