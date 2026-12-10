# VariaType 组件与来源锁定记录

VariaType component source lock

Operating system:
  Debian 12 Bookworm (single target container)

Main web application:
  Flask 3.0.3
  FontTools 4.50.0
  Python 3.11 from Debian 12

Client portal:
  PHP 8.2-FPM from Debian 12
  Nginx from Debian 12
  Portal PHP application reconstructed from public behavior and published source excerpts.
  The exposed .git repository is generated at image build and contains the portal's actual source history.

FontForge:
  Upstream: https://github.com/fontforge/fontforge
  Commit: a1dad3e81da03d5d5f3c4c1c1b9b5ca5ebcfcecf
  Project version: 20230101
  Build: headless, Python scripting and extension enabled
  Vulnerable archive command construction retained from the pinned source revision.

System Python package:
  setuptools 78.1.0
  Installed for /usr/bin/python3, which is used by the privileged validator installer.

Relevant upstream security fixes:
  FontTools CVE-2025-66034
  FontForge CVE-2024-25082
  setuptools CVE-2025-47273

The original private application repository and VM disk are not distributed. The normal Flask and PHP application glue is reconstructed. The vulnerable third-party components are pinned to actual upstream source/releases rather than replaced with simulated handlers.


## 公开参考

- Hack The Box, VariaType machine: https://www.hackthebox.com/machines/variatype
- Logan Dawson, VariaType — HackTheBox Season 10 Walkthrough: https://logandawson.com/writeups/season10/variatype/
- FontTools advisory, CVE-2025-66034: https://github.com/advisories/GHSA-768j-98cg-p3fv
- FontForge upstream fix, CVE-2024-25082: https://github.com/fontforge/fontforge/pull/5367
- setuptools advisory, CVE-2025-47273: https://github.com/pypa/setuptools/security/advisories/GHSA-5rjg-fvgr-3xxf

原始私有 Flask 应用源码和虚拟机磁盘未公开；业务 glue 为独立重建。第三方组件使用真实上游受影响实现，不将自建业务重建误称为原始源码。
