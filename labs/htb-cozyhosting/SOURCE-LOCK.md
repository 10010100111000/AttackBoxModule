# HTB CozyHosting — Source Lock

## Reference identity

- Platform: Hack The Box
- Machine: CozyHosting
- Release: 2023-09-02
- Retirement: 2024-03-02
- Original difficulty / OS: Easy / Linux
- Primary reference: https://0xdf.gitlab.io/2024/03/02/htb-cozyhosting.html
- Independent cross-check: https://blog.hackersonsteroids.org/posts/htb-cozyhosting/
- Additional cross-check: https://samarthdad.com/posts/hackthebox-cozyhosting/
- Independent route/status cross-check: https://theopendoor.jaimecarmena.es/en/cozyhosting.html
- Independent technical notes: https://github.com/het-desai/hackthebox/blob/main/cozyhosting/write-up.md

## Confirmed original environment

| Area | Confirmed reference behavior | Reconstruction |
|---|---|---|
| OS | Ubuntu 22.04 family | Ubuntu 22.04 base |
| Public services | TCP/22 OpenSSH 8.9p1; TCP/80 nginx 1.18 | SSH and nginx on 22/80; package patch revisions may follow the current Ubuntu 22.04 repository |
| Backend | Java 17, Spring Boot 3.0.2 | Exact Spring Boot parent version and Java 17 |
| Application | cloudhosting-0.0.1.jar, main class htb.cloudhosting.CozyHostingApp | Same artifact filename and package identity |
| Backend bind | Spring application listens on 127.0.0.1:8080 | Preserved; only nginx is player-facing |
| Reverse proxy | nginx forwards HTTP to the Spring application | Preserved |
| Database | PostgreSQL 14, database cozyhosting, loopback only | PostgreSQL 14 and loopback-only listener |
| Tables | users and hosts | Both tables retained; maintenance_note is a TTP-only field for the additional Web checkpoint |
| Accounts | kanderson (User), admin (Admin) | Original bcrypt hashes and role names retained |
| Application identity | Spring Boot process runs as app (UID 1001) | Dedicated app account, UID 1001 |
| Local user | josh; SSH password is reused from the cracked admin bcrypt hash; public enumeration shows UID/GID 1003 | Dedicated josh account, UID/GID 1003, with the matching SHA-512 crypt password hash baked into the OS account |
| Root boundary | josh may run /usr/bin/ssh * as root | Exact sudoers command rule retained |

## Public application behavior

- The public landing page is a Cozy Hosting marketing site. The visible navigation is Home, Services, Pricing and Login; the ordinary section links stay on the same page.
- The public landing page screenshot identifies the FlexStart-era BootstrapMade visual system and Bootstrap 5.2.3.
- /login is a compact centered username/password form with a Remember me checkbox.
- GET /logout invalidates the current session and returns HTTP 204 No Content.
- /admin is authenticated and renders the Cozy Cloud Admin Dashboard. The public screenshot shows a top account bar, a Recent Sales table, a Running software donut chart and the Include host into automatic patching form.
- The dashboard maintenance form submits host and username directly to POST /executessh. Its visible fields are empty and show Hostname and Username placeholders.
- /addhost appears in the original Actuator mappings as a ParameterizableViewController view mapping. The extracted original JAR contains only index.html, login.html and admin.html; it has no addhost.html. Do not invent an Add Host page or a host-registration API. Preserve the mapping as an original dead-end/rabbit-hole; its exact HTTP result has not been independently captured.
- /executessh validates the hostname and rejects whitespace in the username, then constructs a shell command using the unescaped username. The resulting Bash command-injection boundary is intentional and must remain reproducible.

The original application source was not available in the inspected public material. The application is therefore independently reconstructed against the documented route behavior, screenshots, database schema, response behavior, and Spring Boot dependency/version evidence. It is not claimed to be the original private source tree.

## Spring Boot Actuator behavior

The reference exposes these endpoints publicly:

- /actuator
- /actuator/health
- /actuator/beans
- /actuator/env
- /actuator/mappings
- /actuator/sessions

/actuator/sessions returns a map from active session IDs to principal names. The original administrator-side session is associated with kanderson. Replacing the browser's JSESSIONID with that live ID opens /admin as K. Anderson.

The reconstruction uses genuine Spring Session JDBC storage. The stock Spring Boot 3.0.2 Sessions endpoint requires a username query parameter and returns a list of session descriptors, which does not match the observed CozyHosting response. To preserve the original public contract, the stock SessionsEndpoint auto-configuration is excluded and a custom Actuator endpoint with the same ID reads the actual SPRING_SESSION table. It returns a map of active session IDs to principal names, using UNAUTHORIZED for sessions without a principal. No session IDs or principal values are hardcoded in the response: the endpoint queries real JDBC-backed Spring Session rows. It seeds a real authenticated kanderson SecurityContext in that repository and refreshes the session on a schedule so it remains available during a lab session.

## Command execution boundary

The reference's /executessh behavior is:

1. Validate the hostname separately.
2. Reject whitespace in the username.
3. Construct an SSH command using username@host.
4. Pass the concatenated command through Bash.

The unescaped username remains the vulnerable input. ${IFS} and Bash brace expansion are valid shell-level whitespace alternatives. The reconstruction uses a real /usr/bin/ssh process and /bin/bash -c; it does not simulate command output or expose a test-only command endpoint.

The application process runs as app, not root. /app/cloudhosting-0.0.1.jar is readable by app, while /home/josh and /root remain inaccessible to that process.

## Database model and TTP-only checkpoint

The original users table has name varchar(50), password varchar(100) and a PostgreSQL enum column role. The enum values observed in the rows are User and Admin. The users table is keyed by name. Public schema output also confirms a foreign key from hosts.username to users.name and a hosts_id_seq sequence.

The exact non-key columns of the original hosts table were not established by the public evidence. The reconstruction keeps the confirmed username foreign key and uses the original form defaults localhost/kanderson. The additional maintenance_note column and its Web Flag are explicitly TTP-only; the note is rendered inside the existing blue Please note area on /admin. It is not an original HTB flag and does not introduce a new page or route.

## JAR and database evidence

The reference JAR exposes this configuration:

- spring.datasource.url=jdbc:postgresql://localhost:5432/cozyhosting
- spring.datasource.username=postgres
- spring.datasource.password=Vg&nvzAQ7XxR

The original users table contains:

- kanderson — $2a$10$E/Vcd9ecflmPudWeLSEIv.cvK6QjxjWlWXpij1NVNV3Mm6eH58zim — User
- admin — $2a$10$SpKYdHLB0FOaT7n3x72wtuS0yR8uqqbNNpIPjUb2MZib3H9kVO8dm — Admin

The admin bcrypt hash recovers to manchesterunited, which is reused as the local josh password. The reconstruction keeps the plaintext password out of the target Dockerfile, image build arguments, seed SQL and runtime environment; the matching SHA-512 crypt hash is installed for josh.

## Root boundary

sudo -l for josh reports:

(root) /usr/bin/ssh *

OpenSSH's ProxyCommand is executed locally by the SSH client. When that SSH client is run through the sudo rule, the ProxyCommand runs with root privileges. The reconstruction preserves this exact command boundary and places the Root Flag at /root/root.txt.

## Challenge and Flag scope

Three cumulative Challenges are used:

1. Web Security — public Actuator session disclosure, takeover of the seeded kanderson session and the TTP-only maintenance-record Web Flag.
2. Linux Fundamentals — the complete Web foothold followed by the real app command-execution context, JAR/database credential discovery, offline bcrypt recovery, SSH password reuse and the User Flag.
3. Linux Privilege Escalation — the full preceding path followed by the real sudo SSH / ProxyCommand boundary and Root Flag.

The original machine has User and Root flags. The Web Flag is an explicitly additional TTP training checkpoint stored in a maintenance note in the authenticated host inventory; it is not represented as an original HTB flag.

## Deliberate platform adaptation

The original nginx configuration redirects the public IP to cozyhosting.htb. TryToPwn does not use *.htb challenge domains. The reconstruction accepts the platform-provided target address directly and does not require a hosts-file edit or a VHost-discovery detour. The hostname filter and username injection behavior remain intact; HTTP Host routing is not a learning objective here.

## Frontend source and assets

The original decompiled cloudhosting-0.0.1.jar template set was located in a public extracted-JAR reference: index.html (FlexStart, Bootstrap 5.2.3), login.html and admin.html (NiceAdmin, Bootstrap 5.2.3). The current TTP templates restore the original section copy, pricing tiers and business content while retaining local TTP styling and real Thymeleaf bindings for the protected maintenance note and form. The original JAR contains no addhost.html. The original illustration binaries are not currently part of this reconstruction; local CSS/Bootstrap Icons are used for the corresponding visual placeholders. BootstrapMade attribution is retained.

- Bootstrap 5.2.3 (org.webjars.npm:bootstrap)
- Bootstrap Icons 1.11.3 (org.webjars.npm:bootstrap-icons)

All assets are served locally; no remote CDN is required at runtime. The UI remains a real Thymeleaf application backed by the actual Spring routes and PostgreSQL data, not static mock pages.

## Acceptance mapping

| Reference fact | Implementation | Required verification |
|---|---|---|
| FlexStart-style public landing and centered login | templates/index.html, templates/login.html and cozy-ui.js | Browser smoke; Home/Services/Pricing navigation, four pricing tiers, footer, Remember me control and working back-to-top |
| Cozy Cloud dashboard | /admin, templates/admin.html, local ECharts and cozy-ui.js | Anonymous 401; stolen kanderson session returns 200; sales table, interactive Running software pie chart, notification dropdown, maintenance form, footer and working back-to-top render |
| /addhost mapping | Original ParameterizableViewController mapping; no addhost.html in the extracted JAR | Preserve mapping; do not create an invented page or CRUD workflow; exact response remains unverified |
| Logout | CozySiteController GET /logout | HTTP 204; session invalidated and subsequent /admin request returns 401 |
| Live session disclosure | Spring Session JDBC + Sessions actuator | /actuator/sessions exposes the seeded live session ID |
| Maintenance note checkpoint | hosts.maintenance_note and /admin note area | Web Flag is rendered only after the session takeover |
| SSH maintenance form | /executessh | Normal failed SSH response and username command-injection behavior |
| App execution identity | Bash-injected id callback | Independent client receives uid=1001(app) |
| JAR disclosure | /app/cloudhosting-0.0.1.jar | Independent client retrieves the real JAR and reads its embedded properties |
| PostgreSQL access | Real PostgreSQL 14 and original DB credential | Injected psql query returns the actual admin bcrypt hash |
| Credential recovery | Original bcrypt hash | Offline candidate recovery yields the reused password |
| User access | OpenSSH josh account | Independent client logs in and reads exact User Flag |
| Root escalation | sudo /usr/bin/ssh * + ProxyCommand | Independent client obtains exact Root Flag through the real sudo path |

## Sources

- 0xdf, HTB CozyHosting: https://0xdf.gitlab.io/2024/03/02/htb-cozyhosting.html
- Guilherme Alves, CozyHosting: https://blog.hackersonsteroids.org/posts/htb-cozyhosting/
- Samarth Dad, CozyHosting: https://samarthdad.com/posts/hackthebox-cozyhosting/
- The Open Door, CozyHosting: https://theopendoor.jaimecarmena.es/en/cozyhosting.html
- Het Desai, CozyHosting: https://github.com/het-desai/hackthebox/blob/main/cozyhosting/write-up.md
- Extracted original JAR template reference: https://github.com/Fakechippies/Fakechips-Writeups/tree/8497cdbc9cebe8d979b95a8ae4dbd2ebeb185b18/HacktheBox/CozyHosting/src/BOOT-INF/classes/templates
- Spring Boot 3.0.2 Actuator and Spring Session behavior are exercised through the actual pinned dependencies in the Lab.
