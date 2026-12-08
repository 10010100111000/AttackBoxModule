# HTB Editor — Lab Implementation Plan

**Status:** selected; source-first research completed; implementation not yet validated  
**Branch:** `lab/htb-editor`  
**Lab slug:** `editor`  
**Source machine:** Hack The Box Editor (Linux / Easy)  
**Selection date:** 2026-12-08

## 1. Why Editor

Editor is a distinct source machine already present in the frozen HTB candidate inventory and is not an existing Lab in `main`. It adds two useful, independently verifiable vulnerability mechanisms that are not represented by the existing Codify implementation:

- Unauthenticated XWiki SolrSearch macro / Groovy evaluation leading to code execution (CVE-2025-24893).
- Netdata `ndsudo` SUID helper trusting caller-controlled `PATH` (CVE-2024-32019).

The source machine is retired. The official HTB synopsis and two independent technical writeups corroborate the intended chain.

## 2. Source-first evidence

- Official machine: https://www.hackthebox.com/machines/editor
- Primary technical writeup: https://0xdf.gitlab.io/2025/12/06/htb-editor.html
- Independent technical writeup: https://thehacksparrow.com/editor/
- XWiki advisory: https://github.com/xwiki/xwiki-platform/security/advisories/GHSA-rr6p-3pfg-562j
- XWiki CVE record: https://nvd.nist.gov/vuln/detail/CVE-2025-24893
- Netdata advisory: https://github.com/netdata/netdata/security/advisories/GHSA-pmhq-4cxq-wj93
- Netdata CVE record: https://nvd.nist.gov/vuln/detail/CVE-2024-32019

### Confirmed versions and behavior

- XWiki 15.10.8 is identified in the original machine's page footer. The genuine vulnerable package is `org.xwiki.platform:xwiki-platform-search-solr-ui`.
- CVE-2025-24893 affects XWiki versions before 15.10.11 in the 15.10 branch; the official advisory describes unauthenticated code execution through `SolrSearch` and Groovy macro evaluation.
- The original service fingerprint identifies Jetty 10.0.20 and Java-based XWiki.
- CVE-2024-32019 affects Netdata Agent versions >=1.45.0 and <1.45.3 (and the corresponding 1.44 development range). The genuine root-owned SUID `ndsudo` resolves selected external commands using caller-controlled `PATH`.
- The original chain is XWiki guest RCE as `xwiki` -> Hibernate datasource credential reuse -> SSH as `oliver` -> Netdata `ndsudo` PATH injection -> target root.

### Source and reconstruction boundary

The original Editor marketing website and deployment-specific configuration are not confirmed as a public source repository. Reconstruct the small public code-editor product landing site and its real download/docs navigation from observed routes and assets; use the actual upstream XWiki distribution at the vulnerable version rather than recreating XWiki or replacing its parser. Pin and document all runtime artifacts and licenses. The original host's exact Netdata package build must be confirmed from source evidence before final pinning; do not guess a package revision.

## 3. Intended target

One Linux Docker target with:
- Nginx public virtual hosts for the Editor landing site and XWiki documentation site.
- Genuine XWiki 15.10.8 on Jetty, with its normal search and documentation behavior.
- Genuine vulnerable Netdata `ndsudo` build with the documented SUID and PATH lookup behavior.
- OpenSSH for the `oliver` account.
- No privileged container, Docker socket, host namespaces, host mounts, host networking, nested Docker, container escape, or Worker deployment.

Prefer a compact multi-stage image and only the services required by the verified chain. The full XWiki distribution may dominate image size; measure before release and optimize without replacing its real vulnerable implementation.

## 4. Candidate Challenge / Flag boundaries

Start with the two source-machine filesystem objectives only:
1. User Flag for the ordinary `oliver` SSH identity.
2. Root Flag for target-container UID 0 through the genuine `ndsudo` SUID boundary.

Do not add an artificial Web Flag merely because XWiki RCE is the foothold. Additional business Flags or knowledge questions may be introduced only if a distinct, natural, independently verifiable objective emerges. Challenge count and Quiz count are not capped.

## 5. Acceptance gates

1. Pin XWiki 15.10.8 and the exact vulnerable Maven artifact; demonstrate the real vulnerable SolrSearch/Groovy behavior and a patched XWiki 15.10.11 control.
2. Pin a real affected Netdata `ndsudo` build; demonstrate the genuine SUID owner/mode, permitted command resolution and caller-controlled PATH behavior. Include a patched control where feasible.
3. Reconstruct and test normal Editor landing-site and XWiki documentation navigation; all visible links and normal workflows must work.
4. Verify credential discovery and SSH access through the intended chain, not preloaded player credentials.
5. Independently retrieve the exact User and Root Manifest values from a non-root attacker over player-reachable interfaces.
6. Verify restart persistence, isolation, image size, runtime memory and process count.
7. Add Challenge Markdown, Quiz answers, one Lab master writeup and generated Challenge writeups only after the real player path is stable.
8. Update the curriculum, competency mapping and machine research catalog with evidence-based statuses.
9. Synchronize the branch with the latest `main` and run the final PR-head acceptance and regression workflows before one consolidated PR.

No implementation, player-path E2E, merge, GHCR publication or Worker deployment is claimed by this planning commit.
