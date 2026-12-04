# HTB Bamboo — Lab implementation

> Status: implementation started; this file records verified source requirements, not a claim that the target has been built or accepted.

## Source and fidelity boundary

- HTB machine: [Bamboo](https://www.hackthebox.com/machines/bamboo), Linux, Medium, retired.
- Primary technical reference: [0xdf — HTB: Bamboo](https://0xdf.gitlab.io/2026/02/03/htb-bamboo.html).
- Reconstruct one Linux target host. Preserve the original service relationship and the player's need to pivot through the exposed proxy.
- Do not replace PaperCut NG with a mock login, imitation endpoint, or payload-triggered command handler.

## Verified reference topology

| Surface | Reference observation | Reconstruction requirement |
|---|---|---|
| SSH | OpenSSH 8.9p1, Ubuntu build | Keep SSH on the target host for the post-foothold user session |
| HTTP proxy | Squid 5.9 on TCP/3128 | Expose the proxy as the externally reachable web/proxy service |
| Internal application | PaperCut NG on TCP/9191, 9192 and 9195 | Bind application listeners to loopback/private host interfaces so they are discovered and reached through Squid |
| PaperCut version | UI reports 22.0; CVE reference identifies 22.0.5 Build 63914 as affected | Pin and verify the exact installer/build before claiming CVE-2023-27350 fidelity |

The source walkthrough identifies internal PaperCut listeners 9191/9192/9195 by scanning through Squid. The player path uses the real `SetupCompleted` authentication bypass, then the application's native print-scripting configuration and printer scripting workflow to execute code as the `papercut` service user.

## Intended learning objectives

1. Enumerate the exposed Squid proxy and use it to discover an internal-only service.
2. Distinguish an authentication bypass from the subsequent abuse of a legitimate application feature.
3. Reproduce CVE-2023-27350 only with a genuinely affected PaperCut NG build and its real setup-completion/session behavior.
4. Pivot from the PaperCut service identity to root through the observed root-invoked `server-command` executable in a user-writable PaperCut installation directory.

## Critical implementation constraints

- The PaperCut NG installer is a substantial third-party application. Verify download provenance, redistribution/licensing terms, installer architecture, required runtime and final image size before committing to a build strategy.
- The root path must be caused by a real root-context invocation of the writable `server-command` path. Do not substitute a cron script, SUID helper, or direct permission shortcut merely to make the lab easier.
- The proxy must enforce the intended boundary: PaperCut listeners are not directly reachable from the learner-facing target interface, but are reachable through the real Squid proxy.
- Preserve normal PaperCut workflows (login, dashboard, printer inventory, printer configuration, print scripting/configuration and server refresh) rather than building only the vulnerable route.
- Use a single target container and a single externally addressable target IP. Keep internal services on loopback or a private container interface as required by the verified topology.

## Acceptance gates

- [ ] Confirm exact PaperCut NG installer/build and CVE-2023-27350 applicability.
- [ ] Confirm legal/technical feasibility of including the genuine installer in the build pipeline.
- [ ] Build and start Squid, OpenSSH and the genuine PaperCut application in one target container.
- [ ] Verify normal PaperCut business workflows from the player-facing browser.
- [ ] Verify PaperCut ports are inaccessible directly and accessible through Squid.
- [ ] Verify the real SetupCompleted authentication bypass and native print-scripting execution path.
- [ ] Verify the actual root process invokes the writable `server-command` and that the permission boundary is authentic.
- [ ] Add versioned Flag manifest and initialize User/Root Flags in their real target locations.
- [ ] Add Challenge records, Lab writeup mother manuscript and generated Challenge writeups after the implementation and Flag layout are verified.
- [ ] Add PR CI for image build/startup/health, ports, key business paths and Flag/Challenge consistency.
- [ ] Update curriculum/catalog and generated coverage reports.

## Evidence

- HTB machine synopsis: Bamboo is a Linux Medium machine whose intended chain starts with Squid proxy discovery, reaches PaperCut NG through the proxy, exploits CVE-2023-27350 and finishes through a root process invoking a writable script.
- 0xdf reference observations: Squid 5.9; OpenSSH 8.9p1; PaperCut listeners 9191/9192/9195; PaperCut NG 22.0; the `SetupCompleted` route; native print scripting; root invocation of `/home/papercut/server/bin/linux-x64/server-command`.
- Exact package provenance, redistribution permission, image size, and all runtime behavior remain to be independently verified in this repository.
