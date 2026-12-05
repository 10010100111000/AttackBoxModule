# Business Logic Arena — University and Higher-Education Project Research

**Research date:** 2026-12-05  
**Status:** Candidate assessment; no university platform is selected as a final Lab until vulnerable source versions are built and reproduced.  
**Scope:** Higher-education platforms with public upstream source, real institutional use, and business workflows suitable for multiple independent Challenges. Nextcloud is excluded from this shortlist at the user's request.

## 1. Key distinction

University software falls into several different product families. Do not treat all of them as ERP:

- **LMS / MOOC:** courses, enrolment, assignments, quizzes, grading, certificates and learning records.
- **SIS / Education ERP:** admissions, student records, fees, academic terms, course registration, attendance, examinations, results and graduation.
- **Campus ERP:** finance, procurement, HR, payroll, assets, facilities and administration.
- **Institutional repository:** research submissions, metadata, embargoes, review and publication.
- **Library management:** patron accounts, borrowing, holds, renewals, fines, restrictions and discharges.

A project should be selected because its real workflow owns the business rule described by the disclosure, not merely because its marketing page says “education”.

## 2. First priority — Moodle (LMS)

**Upstream:** https://github.com/moodle/moodle  
**License:** GPL-3.0  
**Stack:** PHP, relational database, Moodle plugin ecosystem.  
**GitHub snapshot:** about 7.7k stars / 7.7k forks on 2026-12-05.  
**Assessment:** Best first higher-education project for the Arena. It has strong, direct evidence of use by Chinese universities, a mature and fully public upstream codebase, and many official security announcements affecting real academic workflows.

### Evidence of university use in China

- Shanghai University lists Moodle as one of its campus online teaching systems alongside Blackboard and its own course community: https://its.shu.edu.cn/sytplb/jcfw/wljx.htm
- Moodle 5.2 has an official Simplified Chinese language pack with 96% of strings translated at the time of this research: https://download.moodle.org/langpack/5.2/
- Xi'an Jiaotong-Liverpool University documents a Moodle-based university teaching platform. Its 2024 deployment had nearly 2,200 courses, supported more than 32,000 students and 2,100 teachers, and integrated with the university's email, academic affairs, student-information and library systems: https://www.xjtlu.edu.cn/zh/study/departments/college-of-industry-entrepreneurs/digital-transformation-research-centre/cases/digital-teaching-infrastructure
- A Chinese higher-education survey of 86 institutions also lists Moodle and Canvas among open-source private-cloud SPOC platform choices. This is historical survey evidence, not a current national market-share estimate: https://www.cernet.edu.cn/xxh/media/yjfz/yjbg/202002/t20200225_1713626.shtml

### High-value business-logic and authorization disclosures

Moodle publishes official security announcements with affected versions, fixed versions, tracker IDs and source commits. The following are candidate reproductions, not a promise that every item should become a separate Challenge. Root causes must be deduplicated.

| Official announcement | Disclosed business behaviour | Business rule / potential Challenge | Version evidence |
|---|---|---|---|
| [MSA-26-0061 / CVE-2026-133074](https://moodle.org/security/) | A teacher could modify user/group quiz overrides belonging to a quiz they were not authorised to manage | Exam accommodation / attempt count / deadline overrides must be scoped to the owning course and quiz | Affected through 5.3.0, 5.2.4, 5.1.8, 4.5.15; fixed 5.3.1, 5.2.5, 5.1.9, 4.5.16. Fix commit 51a015a48fa35fd9d050c97d72bf683b9d964ab3 |
| [MSA-26-0059 / CVE-2026-133072](https://moodle.org/security/) | A teacher could modify sections / slot information belonging to other quizzes | Assessment structure integrity and course ownership | Same affected/fixed release families; fix commit 38542144ba0578961395f5fe95200120a438d7e5 |
| [MSA-26-0058 / CVE-2026-133071](https://moodle.org/security/) | Lesson pages from another course could be viewed and moved into the teacher's own lesson | Learning-content ownership and course boundaries | Same affected/fixed release families; fix commit 17ad8a95a3c79796d399e10232cdd4d7642f018e |
| [MSA-26-0056 / CVE-2026-133069](https://moodle.org/security/) | Forum discussion information could be viewed and discussions in other courses locked | Moderation authority and course ownership | Same affected/fixed release families; fix commit 88e4d206062ebd42ea2bdc4929632bd54af4f2f7 |
| [MSA-26-0054 / CVE-2026-133067](https://moodle.org/security/) | Badge managers could view/edit alignments belonging to other badges | Badge criteria and achievement configuration ownership | Same affected/fixed release families; fix commit 27aa74ce75e6bfcdbb029640f275b5885d65ab23 |
| [MSA-26-0038](https://moodle.org/security/index.php?o=3&p=2) | When enrolling a user and selecting a group, Moodle did not verify that the group belonged to the selected course | Course membership and group assignment integrity | Affected 5.2.0–5.2.1 and 5.1.0–5.1.5; fixed 5.2.2 and 5.1.6; tracker MDL-88538 |
| [MSA-26-0037](https://moodle.org/security/index.php?o=3&p=2) | Users without the required capability could trigger grade-penalty recalculation | Grade calculation / academic record integrity | Affected 5.2.0–5.2.1, 5.1.0–5.1.5 and 5.0.0–5.0.8; fixed 5.2.2, 5.1.6 and 5.0.9; tracker MDL-88585 |
| [MSA-26-0025 / CVE-2026-58344](https://moodle.org/security/index.php?o=3&p=3) | Quiz attempt regrading lacked a CSRF token | Grade-change workflow integrity | Affected 5.2.0, 5.1.0–5.1.4, 5.0.0–5.0.7, 4.5.0–4.5.11; fixed 5.2.1, 5.1.5, 5.0.8 and 4.5.12 |
| [MSA-25-0060 / CVE-2025-67856](https://moodle.org/security/index.php?o=3&p=3) | Badge role criterion could award a badge to a user who did not hold the required role | Eligibility / reward issuance invariant | Affected 5.1.0, 5.0.0–5.0.3, 4.5.0–4.5.7, 4.4.0–4.4.11, 4.1.0–4.1.21; fixed in 5.1.1, 5.0.4, 4.5.8, 4.4.12 and 4.1.22 |

Additional useful disclosures on the same official announcement pages include quiz random-question filter IDOR (MSA-26-0062), feedback-template IDOR (MSA-26-0053), grade feedback missing group/enrolment checks (MSA-26-0046), grade item visibility (MSA-26-0048), and group-access checks in grade web services (MSA-26-0016).

### Moodle Challenge design potential

A single Moodle instance can naturally host several distinct Challenge paths:

1. **Course/group membership:** assign a user to a group that belongs to a different course.
2. **Exam accommodations:** modify another course's user/group quiz override (deadline, extra time, attempt policy).
3. **Assessment structure:** alter another course's quiz sections / question slots.
4. **Grade workflow:** trigger unauthorised regrading or grade-penalty recalculation.
5. **Badge eligibility:** satisfy a badge criterion incorrectly because role membership is not verified.
6. **Learning content lifecycle:** move lesson pages or restore wiki versions across course boundaries.
7. **Forum moderation:** lock a discussion in a course the actor does not manage.

Do not turn every similar missing-capability bug into a separate Challenge. Keep only scenarios with a distinct business outcome and meaningful player workflow. Prefer normal Moodle pages and browser interactions; use the underlying web service only when that is how the real UI performs the action.

### Deployment fit

Moodle is the best first candidate for a single self-contained Lab, but it still needs a relational database, persistent moodledata, and scheduled cron tasks. A one-container image can bundle the processes for the isolated training target, but this must be validated; do not pretend the upstream production topology is a single process.

## 3. Second priority — Open edX (MOOC / LMS)

**Upstream:** https://github.com/openedx/edx-platform  
**Stack:** Python / Django, multiple services and XBlocks.  
**GitHub snapshot:** about 8.1k stars / 4.3k forks on 2026-12-05.  
**Assessment:** Strong candidate for identity, account activation, staff roles, SSO/LTI integration and grade pass-back. It complements Moodle rather than duplicating it exactly.

### Chinese higher-education relevance

Tsinghua University documents that XuetangX was built by its computer-science team using the open-source code repository developed and made freely available by edX. The same page explains that XuetangX is independent from edX.org: https://www.tsinghua.edu.cn/en/info/1489/11148.htm

The Open edX community's list of powered-by sites also lists XuetangX / Tsinghua: https://openedx.atlassian.net/wiki/spaces/COMM/pages/162245773/Sites%2Bpowered%2Bby%2BOpen%2BedX%2BPlatform

### Source-level business-logic candidates

| Advisory / CVE | Disclosed behaviour | Business invariant | Evidence |
|---|---|---|---|
| [GHSA-m6rg-rp98-4crw / CVE-2026-34736](https://github.com/openedx/edx-platform/security/advisories/GHSA-m6rg-rp98-4crw) | An unauthenticated attacker could bypass email activation by combining an API response exposing activation_key with the OAuth2 password grant issuing tokens to inactive users | Account activation must be proven before the account is treated as active | Affected Maple through releases before Ulmo; fixed in Ulmo. Maintainer fix commit ad342ae16e6af0b46460ca05f47697ac755feba8 |
| [GHSA-rh64-vc2h-7wfj / CVE-2025-68270](https://github.com/openedx/edx-platform/security/advisories/GHSA-rh64-vc2h-7wfj) | CourseLimitedStaff could access/edit Studio courses when the role was granted at organisation scope | Organisation-level and course-level roles must not be treated as equivalent | Maintainer fix commit 05d0d0936daf82c476617257aa6c35f0cd4ca060 |
| [GHSA-99vw-2wrq-xh9x](https://github.com/openedx/edx-platform/security/advisories/GHSA-99vw-2wrq-xh9x) | A still-valid JWT restored is_staff=True after an administrator had revoked staff access | Revocation must not be undone by stale client claims | Affected releases before Redwood; patched in Redwood |
| [GHSA-7j9p-67mm-5g87 / CVE-2023-23611](https://github.com/openedx/xblock-lti-consumer/security/advisories/GHSA-7j9p-67mm-5g87) | An integrated LTI tool could submit grades for another LTI XBlock by supplying its resource_link_id | Grade pass-back must bind the score to the authorised tool, line item and XBlock | lti-consumer-xblock 7.0.0–7.2.1 affected; fixed in 7.2.2, commit 252f94bd182cd0962af9251015930cb55ec515d7 |

### Deployment fit

Open edX is more complex than Moodle and typically uses multiple services. It is a strong research target, but should not be the first implementation under the one-container/no-Compose constraint. First prove the vulnerable source and determine whether a self-contained training image is realistic without replacing upstream components.

## 4. First ERP-specific candidate — OpenEduCat Community Edition

**Upstream:** https://github.com/openeducat/openeducat_erp  
**License:** LGPL-3.0 according to the repository's LICENSE file.  
**Base:** Odoo 19.0 branch.  
**GitHub snapshot:** about 919 stars / 798 forks and 1,715 commits on 2026-12-05.  
**Assessment:** The strongest dedicated open-source higher-education ERP candidate found in this pass.

The public Community Edition repository contains separate modules for admission, assignment, attendance, classroom, core student/faculty records, examinations, facilities, fees, library, parent and timetable workflows. Verify the exact Community-vs-Enterprise boundary against the pinned repository tag: some advertised LMS, quiz, advanced parent-portal and OMR features are Enterprise add-ons and must not be assumed to be in the public Community Edition.

The vendor claims 1,000+ institutions and 3M+ students and lists named university customers. These are vendor-reported deployment figures, not independently audited adoption statistics: https://www.openeducat.org/clients/ The vendor also advertises Mandarin support for its China offering; the completeness of the Community Edition translations still needs to be checked against the actual source package: https://www.openeducat.org/zh/education-software-china/

### Business logic coverage

- Admission application → approval → student conversion.
- Student / guardian / faculty account binding.
- Course, batch and academic-term enrolment.
- Attendance and attendance corrections.
- Exam sessions, hall tickets, marks entry, grading and result publication.
- Fee structure, invoices, payment recording and receipts.
- Library issue/return and fines.
- Timetable and room/faculty assignment.

### Security research status

No sufficiently detailed, confirmed public HackerOne disclosure or upstream security advisory covering a distinct OpenEduCat business-logic flaw was verified in this research pass. This does **not** mean the project is secure; it means it is not yet an evidence-backed vulnerability candidate.

The next research step should inspect actual controllers/models and Odoo access rules around:
- student/guardian record ownership;
- admission state transitions;
- fee invoice/payment reconciliation;
- exam mark entry and result publication;
- attendance correction;
- multi-company / multi-campus access.

Only promote a finding after a reproducible source-level issue or a confirmed disclosure is found.

## 5. Secondary ERP candidate — Frappe Education + ERPNext

**Upstream:** https://github.com/frappe/education  
**License:** GPL-3.0 (license.txt in the repository).  
**Stack:** Python / Frappe / ERPNext / Vue UI.  
**GitHub snapshot:** about 722 stars / 511 forks on 2026-12-05.

Frappe Education is an ERPNext-based education-management app with student and teacher records, admissions, fees, course scheduling, exam planning, attendance and a student portal. It can combine academic records with ERPNext accounting and other business processes.

Frappe publishes education-sector customer stories, including schools, academies and education organisations; these are useful deployment examples but do not prove broad adoption by large universities: https://frappe.io/stories?industry=Education

### Security lead — unverified

GitHub issue [#406](https://github.com/frappe/education/issues/406) is an open external report alleging broad permission gaps in whitelisted API functions. It is **not** a maintainer-confirmed vulnerability or published security advisory: the issue has no assignee or linked fix, and the repository's public Security tab showed zero published advisories during this research pass.

I independently inspected the current public develop source at commit [05d545cbfa5972e4103d46cd69ad8b23061184e1](https://github.com/frappe/education/commit/05d545cbfa5972e4103d46cd69ad8b23061184e1):
- In education/education/api.py, collect_fees is whitelisted and directly calls frappe.db.set_value for paid_amount and outstanding_amount without an explicit permission check in that function. This is a strong fee-ledger integrity lead because db.set_value bypasses normal document permission checks.
- enroll_student is whitelisted and passes ignore_permissions=True to get_mapped_doc. This is a strong admissions/enrolment lead that needs a real role-level runtime test.
- The issue also alleges cross-student attendance and assessment-result changes. The current Student Attendance and Assessment Result DocTypes list Academics User for create/write while Student is read-only, and the API functions call document save/submit paths. Therefore the claim that any authenticated student can perform those operations is **not established by the API source alone**; the effective Frappe permission path must be tested.

This is now a **high-priority source-audit lead**, not a confirmed Challenge. The next step is to choose a stable release (not assume develop is the affected release), reproduce the fee and enrolment flows with a low-privilege Student account, inspect the actual database rows, and compare against a patched commit or a minimal permission fix. Do not turn all eight claims in issue #406 into eight Challenges without validating each one.

## 6. University library and research systems

These are not ERP or LMS products, but they are real university business systems with useful lifecycle logic.

### DSpace — institutional research repository

**Upstream:** https://github.com/DSpace/DSpace  
**License:** BSD-3-Clause  
**GitHub snapshot:** about 1.1k stars / 1.5k forks.  
**Adoption evidence:** DSpace's official registry lists 3,503 registered sites, including university repositories such as Cambridge and Haliç University. The registry is self-reported, so treat it as a count of registered instances rather than an audited deployment total: https://dspace.org/registry/

Potential workflows:
- researcher identity and submitter permissions;
- deposit → metadata review → approval → publication;
- embargo and delayed release;
- collection/community ownership;
- item withdrawal, reinstatement and policy changes;
- file/version replacement and approval freshness.

No specific business-logic disclosure is accepted yet from this pass; research its advisories and issue history before selecting a Challenge.

### Koha — integrated library system

**Upstream:** https://github.com/Koha-Community/Koha  
**License:** GPL-3.0-or-later  
**University use evidence:** Karlsruhe Institute of Technology (KIT) announced it adopted Koha for its university library, launching in December 2023: https://www.kit.edu/kit/english/pi_2024_002_open-source-paradigm-shift-in-library-management.php

Potential workflows:
- patron registration and account status;
- borrowing limits and circulation rules;
- holds, renewals and queues;
- overdue fines, fee payments and restrictions;
- discharge / account clearance;
- staff override and patron category rules.

A relevant security lead is [CVE-2024-24336](https://nvd.nist.gov/vuln/detail/cve-2024-24336), where stored XSS in circulation-note / patron-restriction fields could lead to CSRF and unauthorised username/password changes. This is primarily a chained web vulnerability, not a pure business-logic flaw; use it only if the training objective explicitly covers account lifecycle through a real library workflow.

## 7. What Chinese universities commonly use — and the source-code limitation

Chinese university platforms are not dominated by one open-source stack. Public university pages and higher-education surveys show a mixture of:
- teaching / MOOC: 超星、智慧树、雨课堂、学堂在线、中国大学MOOC;
- campus LMS: Moodle, Blackboard and institution-built systems;
- academic affairs / student affairs / campus ERP: vendors such as 正方、强智、青果、金智 and other local providers.

Examples:
- XJTLU and Shanghai University document real Moodle use (see above).
- Tsinghua documents XuetangX as an edX-open-source-derived platform (see above).
- Yang'en University published a 2024 visit to Qiangzhi and Qingguo to discuss academic-management and student-management system deployment: https://www.yeu.edu.cn/2024/0711/c1340a45048/page.htm
- A university system-integration document lists Zhengfang, Qiangzhi, Qingguo, JinZhi and other vendors: https://www.hnmeida.com.cn/__local/0/BD/D4/7A9590ECDAE794EEAB43BD0E1DE_BD96E1DA_362FAC9.pdf

Many domestic academic-affairs, student-affairs and campus-ERP products are proprietary. Their deployment prevalence makes them interesting research targets, but it does not give us the source needed for an exact upstream reproduction. Do not pretend a custom Flask page is the original Zhengfang or Qiangzhi system.

## 8. Recommended order for the Arena

| Priority | Project | Why | Current status |
|---|---|---|---|
| 1 | Moodle | Strong Chinese university usage evidence, public GPL source, many official workflow/authorization disclosures, manageable compared with other platforms | Best first higher-ed Lab |
| 2 | OpenEduCat Community Edition | Dedicated university ERP with admission, student, exam, fee, library and timetable modules | Best ERP-specific source candidate; source-level vulnerability research still needed |
| 3 | Open edX | Strong China connection through XuetangX and high-value activation, role, JWT and grade-passback advisories | Strong second LMS; deployment complexity is high |
| 4 | Frappe Education + ERPNext | Open-source academic management plus ERP finance, fees and business records | Secondary ERP; issue #406 is unverified |
| 5 | DSpace | High institutional repository adoption and rich deposit/review/embargo workflows | Future research target |
| 6 | Koha | Real university-library deployment and circulation/fees/account workflows | Future research target; current lead is mostly XSS/CSRF |

## 9. Source acceptance and packaging rules

For every candidate:
1. Confirm actual university use from a university, project community or transparent customer case; label vendor-reported figures as such.
2. Confirm the exact Community/Enterprise license boundary.
3. Lock the exact vulnerable upstream release or commit and its fix.
4. Read the actual controller, model, service, permission rule and database transition.
5. Build the upstream application without replacing its business logic with a custom mock.
6. Reproduce normal and abnormal workflows through the real UI where possible.
7. Verify a persistent academic or financial record changed (enrolment, grade, fee payment, attendance, badge, course membership, repository item, library loan).
8. Use independent player-side HTTP/browser tests and negative controls.
9. Do not convert a low-confidence issue, vendor marketing claim or unactioned GitHub issue into a “confirmed vulnerability”.
10. Keep one Docker image per Lab and avoid Docker Compose. Where the upstream requires a database, cache, cron or worker, validate a self-contained packaging approach before committing to that project. Do not force Open edX, DSpace or Koha into one container if it requires modifying upstream internals or creates an unmaintainable image.

## 10. Explicitly excluded

- **Nextcloud:** removed from the Arena candidate list at the user's request.
- **Custom Flask replicas as final source:** MarketHub / Restaurant prototypes are not upstream reproductions. They remain research sketches only until their scenarios are moved to a real upstream project or explicitly classified as report-guided adaptations.
- **Closed-source Chinese campus systems:** may inform future report-guided adaptations, but cannot be claimed as exact source reproductions without the vendor source and a lawful affected build.
