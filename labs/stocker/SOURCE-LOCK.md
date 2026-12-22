# Stocker Source Lock

## Cross-checked references
- 0xdf: https://0xdf.gitlab.io/2023/06/24/htb-stocker.html
- IppSec: https://www.youtube.com/watch?v=fWMHh8GYqJE
- Independent walkthrough: https://01xjb.github.io/writeups/hackthebox/linux/easy/stocker/
- Independent route/source notes: https://erichogue.ca/2023/06/HTB/Stocker
- Recovered package metadata and public-site fingerprint: https://github.com/bryanmcnulty/bryanmcnulty.github.io/blob/c0e020a83bdc61075e580748b41d06b7330364e4/_posts/2023-06-24-htb-stocker.md

## Confirmed environment and implementation mapping

| Area | Evidence | Reconstruction |
|---|---|---|
| OS | Ubuntu 20.04 / OpenSSH 8.2p1 Ubuntu package | Ubuntu 20.04 |
| Public HTTP | Nginx 1.18.0 | Nginx from Focal |
| Public site | Static furniture site; Eleventy 2.0.0 fingerprint | Local static site with the same role and navigation |
| Development site | Node.js + Express, login and store | Express 4.18.2 behind a Host-based Nginx virtual host |
| Database | MongoDB URI uses database user dev, database dev, authSource=admin | MongoDB 4.4.29 pinned as a reconstruction choice, loopback only |
| App dependencies | express 4.18.2, express-session 1.17.3, connect-mongo 4.6.0, mongoose 6.7.5, md5 2.3.0, puppeteer 19.3.0 | Pin recovered package versions |
| PDF | Creator Chromium; Producer Skia/PDF m108 | Puppeteer 19.3.0 and matching Chromium |
| User | SSH as angoose; MongoDB password reused | Preserve username and credential reuse |
| Root | sudo allows /usr/bin/node /usr/local/scripts/*.js | Preserve exact sudoers command and wildcard behavior |

The exact original MongoDB server release and Ubuntu package revisions are not consistently established. MongoDB 4.4.29 is an implementation pin, not a claim about the original VM.

## Confirmed original player path
1. TCP/80 redirects an IP-based request to the public Stocker hostname.
2. The public static site is distinct from the development application.
3. Host-header enumeration discovers the development virtual host.
4. The development login passes submitted JSON values directly into a MongoDB query, allowing NoSQL operator injection.
5. The authenticated store contains four products. The browser maintains the basket until purchase submission.
6. The purchase endpoint stores client-supplied item fields. The purchase-order route inserts item titles into HTML without output encoding and renders the document with Puppeteer/Chromium.
7. HTML/JavaScript injected through an item title executes in the server-side PDF browser. Chromium local-file loading discloses the application source under /var/www/dev.
8. The source contains the MongoDB connection password, which is reused for SSH as angoose.
9. angoose can run Node.js as root through the sudoers wildcard.
10. The original machine has two OS Flags: User and Root. No original Web Flag is evidenced.

## Required application scope
- Public static furniture/home-goods landing page with local CSS and images.
- Separate development login and store pages, four seeded products, cart, order submission and PDF retrieval.
- Real MongoDB persistence for users, products, orders and Express sessions.
- Real Puppeteer/Chromium PDF rendering; no static PDF or mocked response.
- Preserve vulnerable JSON-to-Mongoose login query, unescaped order-title HTML, Chromium local-file access, source-disclosed DB credential, SSH password reuse and sudo wildcard behavior.
- Preserve five root-owned Node.js/MongoDB maintenance utilities.
- Run the web app and PDF browser as www-data; keep angoose and root as separate identities.
- MongoDB listens only on 127.0.0.1. The release Flag directory must be root-only.

## TryToPwn adaptations
- Use stocker.ttp and dev.stocker.ttp instead of the original .htb names. Only stocker.ttp is the initial hostname; dev.stocker.ttp remains discoverable.
- Consolidate services into one isolated Linux container while preserving user identities and loopback-only MongoDB.
- Nginx listens on TCP/80; SSH listens on TCP/22.
- Use versioned User and Root Flags. Do not invent a Web Flag.
- No Docker socket, nested Docker, privileged container, host mount, host PID namespace or host escape.

## Challenge plan
- stocker-user: Web Security; independently starts at stocker.ttp and covers NoSQL authentication bypass, PDF-renderer HTML/JavaScript execution, local file disclosure, credential reuse and SSH User Flag.
- stocker-root: Linux Privilege Escalation; independently repeats discovery and foothold, then validates sudo Node.js wildcard traversal and Root Flag. The User Flag is an intermediate milestone.

## Evidence limits
The original custom application source repository has not been confirmed publicly. This is an evidence-based reconstruction from recovered source excerpts, package metadata, screenshots, service fingerprints and independent walkthroughs, not a byte-for-byte copy of the original VM.
