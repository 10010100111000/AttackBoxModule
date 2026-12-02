# Dog — Lab operator solution notes

> Internal solution. Keep this document out of player-facing Challenge prompts.

## Native application discovery

Identify the publicly reachable Backdrop CMS site. Visit its normal article, search and account pages to establish that this is a genuine web application. Enumerate the web root for deployment artifacts, recover the HTTP-exposed Git metadata and inspect **committed** rather than merely currently served files. The committed historical settings file contains the shared site database credential; the historical update configuration contains the CMS account's email address.

## Web foothold

Sign into Backdrop's actual account page. The standard Project Installer has a manual archive upload flow; the application supports PHP modules. Review the installed modules and the filesystem access provided to a CMS administrator. From the Web service account, read `/opt/dog/web.txt`. This is an intentional training misconfiguration; no extra mock endpoint has been introduced.

## User and Root

The corresponding lab credential is also valid for the Linux user discovered through routine local reconnaissance. SSH is exposed inside the private training network. The user's home contains `user.txt`. Inspect `sudo -l`: the genuine Bee CLI is an allowed maintenance command. Run Bee against the local Backdrop installation directory; the actual `eval` operation executes PHP under the invoking privilege and provides access to `/root/root.txt`.

## Evidence status

All stages above describe the intended reproduction. Only the earlier native website/business tests have historical success evidence. Do **not** mark the exploit, SSH or Root stages as validated until the corresponding stage-specific CI has passed on this commit.
