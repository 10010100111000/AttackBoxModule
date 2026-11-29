# HTB Headless — source audit and reconstruction notes

**Status: current implementation passes the single-target E2E and generic image build.** This document records the source-backed behavior and the reconstruction boundary; it is not a byte-for-byte copy of the original retired VM.

## Primary references

- Official machine page: https://www.hackthebox.com/machines/headless
- 0xdf write-up with disclosed application source: https://github.com/0xh7ml/htb-wiki/blob/38e5d0d0abc6bf85a52586b4221219b0e4b4eb2b/raw/htb-headless.md
- Public source excerpt: https://github.com/ch3ng625/ch3ng625.github.io/blob/848c8e3e4d097515720a24c1600589705c8639ea/_posts/2024-07-21-headless.md
- Independent attack-path reference: https://writeups.csirt.muni.cz/content/htb/Machines/Headless/writeup/
- syscheck source and sudo-path reference: https://github.com/evyatar9/Writeups/blob/3d40d78dd2cf9ce34cc48db405e1b46b076e5b72/HackTheBox/Headless/README.md

Public sources identify Python 3.11.2 and Werkzeug 2.2.2; the exact original Flask version is not established. This reconstruction pins Flask 2.2.2 as a compatible choice.

## Source-backed behavior

### Loopback cookie

The root route checks request.remote_addr. Loopback clients receive the signed admin value; other clients receive user. The is_admin cookie is not HttpOnly. The reconstruction retains the public URLSafeSerializer flow and secret-key value from the disclosed source.

### Stored report and browser review

The support route marks a request when the message contains angle-bracket pairs or double-curly-brace pairs. It records request method, URL and headers, including User-Agent. format_request_info concatenates these values into HTML, and hackattempt.html renders the result with Jinja's safe filter. This is the actual unsafe output context; the User-Agent is not escaped.

The reviewer is a separate Chromium process, not a JavaScript emulator. It first visits the application over loopback to receive the admin cookie, then opens newly stored report URLs. The implementation uses one persistent Chromium process and one DevTools Protocol session, so the same browser context carries the cookie from the loopback visit to the dashboard and report pages.

### Dashboard command injection

The disclosed dashboard handler passes the submitted date field into:

~~~python
script_output = os.popen(f"bash report.sh {date}").read()
~~~

The shell command executes as the real dvir service account. The small report.sh helper prints the ordinary system-health message. The vulnerable command-string construction is preserved.

### sudo relative-path execution

The source-backed /usr/bin/syscheck script checks for EUID 0 and, when initdb.sh is not running, executes:

~~~bash
./initdb.sh 2>/dev/null
~~~

The sudoers rule permits dvir to run /usr/bin/syscheck as root. The relative helper path is resolved from the caller's current working directory. /home/dvir/app is writable by dvir, so a helper created there is executed in the root context when syscheck is invoked from that directory.

## Runtime and boundaries

- Debian 12, Python 3.11, Flask 2.2.2, Werkzeug 2.2.2, itsdangerous 2.1.2.
- Real Chromium headless, OpenSSH, sudo and Bash.
- The original complete website source and all theme assets were not published. Page styling is independently reconstructed; the vulnerable route behavior and components are source-backed.
- The original machine does not require container escape. The root stage is a relative-path execution flaw in a root-run shell script.
- One target image backs three Challenges; no separate testing target or published attacker image exists.

## Flag model

CI generates a versioned User/Root pair and synchronizes the Headless release manifest, image seed files and three Challenge answers. The Dockerfile copies both Flags into the final image. The entrypoint verifies file presence and permissions only. It does not accept runtime Flag variables or randomize Flags on restart.
