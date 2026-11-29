# Union — discovery-led writeup

> This writeup records the full chain for maintainers and reviewers. The three learner-facing Challenges remain separate and do not disclose the solution steps.

## 1. Reconnaissance

Only the HTTP service is initially reachable. SSH is deliberately filtered by the target's own iptables INPUT policy. The public site presents a player eligibility check, so begin with normal browsing and ordinary form submissions rather than guessing hidden routes.

The player lookup is backed by a real MariaDB query. Its result shape is one column, which is important when reasoning about a UNION result. The weak filter rejects a couple of obvious tokens but does not prevent a properly shaped UNION query.

## 2. Qualifier database record

The november database contains players(player) and flag(one). The intended first objective is to discover the one-column table layout and retrieve the versioned UHC qualifier from the actual database result. The token is then submitted through the normal /challenge.php form.

The PHP route uses a real session. On a valid qualifier it redirects to /firewall.php, which invokes the actual iptables binary to allow the requesting client IP inside the container's network namespace. This is why SSH is blocked before admission and reachable afterward.

## 3. Configuration disclosure and SSH

The same SQL injection can invoke MariaDB's native LOAD_FILE function. The uhc database account has the actual global FILE privilege, and the PHP configuration is readable by the MariaDB service. The disclosed application credential is deliberately reused by the operating-system account uhc.

Use the already admitted client address to connect to the real OpenSSH service and retrieve /home/uhc/user.txt. This is the second Challenge's User Flag.

## 4. HTTP Header command injection

The authenticated firewall page chooses X-Forwarded-For when present and concatenates it directly into a shell command passed to PHP system(). The page does not parse or validate the header as an IP address.

The real sudoers rule for www-data permits passwordless commands. Shell metacharacters in the header therefore cause a second command to run with sudo privileges. The resulting command executes as container UID 0 and can read /root/root.txt, the third Challenge's Root Flag.

## 5. Runtime and isolation

All services run inside one target container. MariaDB listens only on loopback. The INPUT policy and SSH admission state are local to the target network namespace. The independent CI attacker is a separate non-root container on an internal-only network; the test does not use host-side file injection, docker exec, privileged mode or host mounts.

The original private PHP source was not released. The reconstructed site follows the public behavior and writeups, while the vulnerable SQL, file, shell, sudo, firewall and SSH operations are implemented by real components.

Full single-instance E2E evidence: https://github.com/10010100111000/AttackBoxModule/actions/runs/46232304853. The test retrieved and compared all three exact release answers from the same target instance.
