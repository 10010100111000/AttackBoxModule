# Stocker Source Lock

## Cross-checked references

- 0xdf primary walkthrough: https://0xdf.gitlab.io/2023/06/24/htb-stocker.html
- IppSec original demonstration: https://www.youtube.com/watch?v=fWMHh8GYqJE
- Independent technical walkthrough with Ubuntu 20.04 and the complete NoSQLi → PDF file read → SSH → sudo path: https://01xjb.github.io/writeups/hackthebox/linux/easy/stocker/
- Independent walkthrough with application route and source excerpts: https://erichogue.ca/2023/06/HTB/Stocker
- Additional independent source/technology notes, including the original package.json and Eleventy fingerprint: https://github.com/bryanmcnulty/bryanmcnulty.github.io/blob/c0e020a83bdc61075e580748b41d06b7330364e4/_posts/2023-06-24-htb-stocker.md

## Confirmed original environment

| Area | Evidence-backed original fact | Reconstruction decision |
|---|---|---|
| OS | Ubuntu 20.04 Focal, inferred from OpenSSH 8.2p1 Ubuntu package and independent machine notes | Ubuntu 20.04 base |
| Public HTTP | Nginx 1.18.0 on TCP/80 | Nginx 1.18 from Focal packages |
| SSH | OpenSSH 8.2p1 on TCP/22 | OpenSSH from Focal packages; password authentication enabled for the intended credential-reuse path |
| Public site | Static furniture/home-goods landing page; Eleventy v2.0.0 fingerprint; links primarily point to sections on the same page | Local static landing site with the same role, navigation shape and local assets |
| Development site | Hidden Host-based site, Node.js + Express; login page and authenticated store | Express application behind a second Nginx virtual host |
| Database | MongoDB; application URI uses database user dev, database dev and authSource=admin | MongoDB 4.4.29 as a documented reconstruction choice; loopback-only |
| Application dependencies | Express 4.18.2, express-session 1.17.3, connect-mongo 4.6.0, Mongoose 6.7.5, md5 2.3.0, Puppeteer 19.3.0 | Pin the versions evidenced by the recovered package.json |
| PDF renderer | PDF metadata identifies Chromium and Skia/PDF m108 | Puppeteer 19.3.0 with its matching Chromium 108 download |
| Local account | SSH foothold is the Linux user angoose; the MongoDB password is reused for SSH | Preserve the same username and credential reuse |
| Privilege boundary | angoose may run /usr/bin/node /usr/local/scripts/*.js as root; wildcard accepts traversal components | Preserve the exact sudoers command shape and a real Node.js execution boundary |

The exact original MongoDB server release and exact Ubuntu package revisions are not consistently established by the public evidence. MongoDB 4.4.29 is therefore an implementation pin, not a claim about the original VM. The recovered application package versions and Chromium PDF metadata are stronger evidence and are pinned.

## Confirmed original player path

1. TCP/80 redirects the IP-based request to the public stocker hostname. The public site is static and does not itself expose the development application.
2. Host-header enumeration discovers the separate development virtual host.
3. The development login accepts JSON. Its MongoDB query directly uses the submitted username and password values, allowing NoSQL operator injection to bypass authentication.
4. The authenticated store exposes four products. The cart is maintained in client-side JavaScript until purchase submission.
5. The purchase endpoint trusts client-supplied basket fields and stores an order. The purchase-order route renders item titles into HTML without output encoding, then uses Puppeteer/Chromium to produce a PDF.
6. HTML/JavaScript injected through an item title executes in the server-side PDF renderer. Chromium can load local file URLs, allowing the player to read the real application source under /var/www/dev.
7. The application source contains the MongoDB connection password. The same password authenticates the local angoose account over SSH.
8. angoose can run Node.js as root through the sudoers wildcard rule. The wildcard matches path traversal, so a player-controlled JavaScript file outside /usr/local/scripts can execute as UID 0.
9. The original machine has two operating-system Flags: user and root. No separate original Web Flag is evidenced.

## Required application scope

- Public static furniture/home-goods landing page with local CSS, JavaScript, images and fonts; no invented dynamic backend on the public host.
- Separate development login and store pages, four seeded products, cart interaction, order submission and purchase-order PDF retrieval.
- Real MongoDB persistence for users, products, orders and Express sessions.
- Real Puppeteer/Chromium PDF rendering; do not replace the renderer with a static PDF or a mock response.
- Preserve the vulnerable JSON-to-Mongoose login query, unescaped order-title HTML rendering, local file URL access in the PDF browser, source-disclosed MongoDB credential, SSH password reuse and sudo wildcard behavior.
- Preserve the five root-owned maintenance scripts as real Node.js/MongoDB reporting utilities, even though they are not all required for the shortest attack path.
- Run the Node.js application and PDF browser as www-data so the PDF file-read boundary cannot read /root/root.txt. The SSH account angoose remains separate.
- MongoDB listens only on 127.0.0.1. Do not expose its port to the player network.

## TryToPwn adaptations

- Replace original public names stocker.htb and dev.stocker.htb with stocker.ttp and dev.stocker.ttp. The public stocker.ttp name is the only initial hosts mapping; dev.stocker.ttp remains discoverable through Host enumeration.
- Consolidate the original services into one isolated Linux Docker target while keeping MongoDB loopback-only and preserving distinct www-data, angoose and root identities.
- Use a single Nginx listener on TCP/80 for the public static site and the development reverse proxy; expose SSH on TCP/22.
- Use versioned User and Root Flags in the platform's immutable release manifest. Do not add a fabricated Web Flag.
- No Docker socket, nested Docker, privileged container, host mount, host PID namespace or container/host escape.

## Challenge plan

- stocker-user: Web Security. Independently starts at the public site and covers the NoSQL authentication bypass, server-side PDF XSS/file disclosure, credential reuse and SSH access to the original User Flag.
- stocker-root: Linux Privilege Escalation. Independently repeats the necessary discovery and foothold path, then validates the sudo Node.js wildcard traversal and original Root Flag. The User Flag is reused as an intermediate milestone.

## Evidence limits

The original custom application source repository has not been confirmed as publicly available. The implementation is an evidence-based reconstruction from recovered source excerpts, package metadata, screenshots, service fingerprints and multiple independent walkthroughs; it is not represented as a byte-for-byte copy of the original VM.
