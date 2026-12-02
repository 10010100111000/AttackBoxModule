# Dog — Lab operator solution notes

> Internal solution. Keep this document out of player-facing Challenge prompts.

## Native application discovery

Identify the publicly reachable Backdrop CMS site. Visit its normal article, search and account pages to establish that this is a genuine web application. Enumerate the web root for deployment artifacts, recover the HTTP-exposed Git metadata and inspect **committed** rather than merely currently served files. The committed historical settings file contains the shared site database credential; the historical update configuration contains the CMS account's email address.

## Web foothold

Sign into Backdrop's actual account page. The standard Project Installer has a manual archive upload flow; the application supports PHP modules. Review the installed modules and the filesystem access provided to a CMS administrator. From the Web service account, read `/opt/dog/web.txt`. This is an intentional training misconfiguration; no extra mock endpoint has been introduced.

## User and Root

The corresponding lab credential is also valid for the Linux user discovered through routine local reconnaissance. SSH is exposed inside the private training network. The user's home contains `user.txt`. Inspect `sudo -l`: the genuine Bee CLI is an allowed maintenance command. Run Bee against the local Backdrop installation directory; the actual `eval` operation executes PHP under the invoking privilege and provides access to `/root/root.txt`.

## Evidence status

All three stage mechanisms were independently validated on a single disposable target at [CI #46993663461](https://github.com/10010100111000/AttackBoxModule/actions/runs/46993663461). The non-root client reconstructed Git history over HTTP and recovered the real CMS credential; native archive installation obtained the Web Flag through HTTP, real SSH recovered User Flag and Bee sudo recovered Root Flag. The exact 0.1.0 manifest and all three Challenge answers matched. The Linux username was an explicit User-stage prerequisite: do not claim this was an uninterrupted interactive full-chain demonstration. Native normal-site operations also passed [CI #46993215824](https://github.com/10010100111000/AttackBoxModule/actions/runs/46993215824).
