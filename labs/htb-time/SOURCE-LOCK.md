# HTB Time — Web-only Source Lock

## Reference identity

- Platform: Hack The Box
- Machine: Time
- Release: 2020-10-24
- Retirement: 2021-04-03
- Original difficulty / OS: Medium / Linux
- Primary technical reference: https://0xdf.gitlab.io/2021/04/03/htb-time.html
- Independent cross-check: https://inesmartins.github.io/htb-write-up-time/index.html
- Additional technical explanation: https://tpetersonkth.github.io/2021/12/25/HTB-Time-Writeup.html
- Vulnerability research: https://blog.doyensec.com/2019/07/22/jackson-gadgets.html
- Advisory: https://advisories.gitlab.com/maven/com.fasterxml.jackson.core/jackson-databind/CVE-2019-12384/

## Confirmed original Web behavior

| Area | Confirmed facts | Reconstruction treatment |
|---|---|---|
| Network | TCP/22 OpenSSH and TCP/80 Apache; no VHost or hosts mapping is required | Keep direct IP:80 entry and SSH service |
| Web application | Online JSON parser with Beautify and Validate modes | Rebuild the actual two-mode application; no unrelated business modules |
| Frontend | PHP index.php handles Beautify and Validate; Validate writes a temporary file under /dev/shm and invokes /usr/bin/jruby /opt/json_project/parse.rb | Preserve the PHP -> JRuby -> Jackson call path and temporary-file lifecycle |
| Jackson clue | Validating an ordinary JSON object returns MismatchedInputException explaining that java.lang.Object requires As.WRAPPER_ARRAY type information | Preserve the visible exception and normal typed-array behavior |
| Deserialization | Jackson ObjectMapper enables default typing and reads the supplied value as Object | Preserve the vulnerable polymorphic deserialization configuration |
| Second serialization | The original parser disables FAIL_ON_EMPTY_BEANS, reads the value as Object, then prints writeValueAsString(obj); Jackson bean serialization discovers Logback getters | Preserve the original SerializationFeature setting and both readValue/writeValueAsString calls. The second pass is required for the DriverManagerConnectionSource getter side effect |
| Gadget | ch.qos.logback.core.db.DriverManagerConnectionSource exposes a JDBC connection getter; H2 JDBC INIT=RUNSCRIPT loads an SQL script from a URL | Use the genuine vulnerable libraries and behavior; no simulated command endpoint |
| Execution identity | The resulting command execution runs as pericles (UID/GID 1000) | Apache/PHP and JRuby validator execute under pericles; webroot remains non-writable |
| Web objective | The resulting pericles context can read /home/pericles/user.txt | Use one immutable TTP User Flag at that natural execution boundary |

## Vulnerable component lock

Independent Time writeups record the original application classpath as:

- jackson-databind 2.9.8
- jackson-core 2.9.8
- jackson-annotations 2.9.8
- logback-core 1.3.0-alpha5
- h2 1.4.199

The original JAR bytes and checksums are not available from the inspected public reports. Pin these observed versions and record artifact hashes during the clean build. The Doyensec research corroborates the vulnerable gadget mechanism.

The GitLab advisory records Jackson Databind 2.x before 2.9.9.1 as affected for CVE-2019-12384; 2.9.9.1 is the fixed 2.9 branch release.

Runtime baseline: the original application invokes JRuby and loads Jackson through JRuby's Java integration. The exact original JRuby/JDK patch releases are not established by the inspected public evidence; the reconstruction pins JRuby Complete 9.2.13.0 on OpenJDK 8 and includes the JDK compiler because H2's source-defined CREATE ALIAS requires javac when compiling Java source.

## Teaching design

This is one standalone Web Security Challenge, not a full Linux Root machine.

Learning outcomes:

1. Distinguish JSON syntax formatting from Java object deserialization.
2. Read the Jackson MismatchedInputException and identify the polymorphic type metadata requirement.
3. Understand why enabling default typing for untrusted input changes the deserialization boundary.
4. Understand why the validation flow's second serialization can invoke bean getters and create side effects.
5. Trace the Logback JDBC connection source to H2's INIT=RUNSCRIPT behavior.
6. Verify the process identity reached through the Web vulnerability.

The Challenge starts directly at the JSON application. Guided questions use player-visible responses and behavior, not hidden source code or Docker configuration. The Challenge must not reveal the gadget class, JDBC parameter, payload or exact exploitation sequence in its prose or hints.

## Explicit scope boundary

- Deliver exactly one Challenge: Web Security.
- The sole Flag is the User Flag at /home/pericles/user.txt, proving server-side execution as pericles.
- Do not create a separate User Challenge, Linux Fundamentals Challenge or Root Challenge.
- The original machine's later systemd timer and local Root privilege-escalation stage are intentionally out of scope.
- Do not install systemd in the target container, do not add cgroup delegation, and do not modify the AttackBox Worker for this Lab.
- The target uses ordinary Apache/PHP and SSH processes in a normal single Docker container. Do not use --privileged, host namespaces, Docker socket access or host mounts.

## Acceptance mapping

| Reference fact | Implementation location | Required verification |
|---|---|---|
| JSON Beautifier | PHP index.php native json_decode/json_encode formatter | Browser submits valid JSON and receives correctly formatted output |
| JSON Validate | PHP index.php -> temporary file in /dev/shm -> JRuby parse.rb -> Jackson ObjectMapper | Ordinary JSON object produces the expected Jackson exception; a valid typed JSON value passes |
| Second serialization | JRuby parse.rb calls readValue then writeValueAsString | The serialization pass invokes the Logback connection getter; H2 can compile and execute the source-defined Java alias using the installed JDK |
| Jackson/Logback/H2 | Pinned classpath with Jackson 2.9.8, Logback Core 1.3.0-alpha5 and H2 1.4.199 | Real remote SQL script is fetched through H2 INIT=RUNSCRIPT |
| Execution identity | Apache/PHP and JRuby run as pericles | Independent external player obtains a shell reporting UID 1000/pericles |
| User Flag | /home/pericles/user.txt and flags/releases Manifest | Exact Manifest Flag is readable in the resulting pericles context |
| Normal services | Apache/PHP, JRuby/Jackson validator and OpenSSH | Browser smoke, health check and SSH daemon checks pass |

## Sources

- 0xdf, HTB Time: https://0xdf.gitlab.io/2021/04/03/htb-time.html
- Inês Martins, HTB Time: https://inesmartins.github.io/htb-write-up-time/index.html
- T. Peterson, HTB Time: https://tpetersonkth.github.io/2021/12/25/HTB-Time-Writeup.html
- Doyensec, Jackson gadgets: https://blog.doyensec.com/2019/07/22/jackson-gadgets.html
- GitLab Advisory, CVE-2019-12384: https://advisories.gitlab.com/maven/com.fasterxml.jackson.core/jackson-databind/CVE-2019-12384/
