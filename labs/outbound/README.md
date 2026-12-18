# Outbound — HTB single-target reconstruction

**Status:** The independent player paths passed in audit CI #156 (Run 49467655420). Normal Roundcube login/session, identity settings, mailbox search and SMTP→Dovecot delivery passed on a separate disposable instance. Webmail, Mailbox, SSH and Root each started from a separate clean target and stopped after retrieving their corresponding exact cumulative Flag set. The test verifies real Roundcube CVE-2025-49113 RCE, Jacob Session password decryption, mailbox contents, SSH credential recovery and below CVE-2025-27591 Root execution. Historical single-instance run #47417084981 remains supporting evidence; the new four-instance run is the independent Challenge acceptance. The Lab master writeup and four Challenge writeups are synchronized from one source.

**Latest verified runtime:** image 440,599,247 bytes; startup 7 seconds; memory 127.4 MiB after acceptance; 42 PIDs. Only TCP/22 and TCP/80 are exposed to players.

**Published image:** `ghcr.io/10010100111000/attackbox-labs:outbound-latest` and immutable tag `outbound-sha-16c37fad0a1e`; digest `sha256:6db791c804892af1155ee0387c0e6bab4a90d1044a2e06c8b416620a1f029bda`.

## Sources and fidelity

- HTB machine: https://www.hackthebox.com/machines/outbound
- Primary walkthrough: https://0xdf.gitlab.io/2025/11/15/htb-outbound.html
- Roundcube 1.6.10 release: https://github.com/roundcube/roundcubemail/releases/tag/1.6.10
- Roundcube CVE-2025-49113: https://nvd.nist.gov/vuln/detail/CVE-2025-49113
- below v0.8.0 source: https://github.com/facebookincubator/below/tree/v0.8.0
- below CVE-2025-27591: https://nvd.nist.gov/vuln/detail/CVE-2025-27591

Roundcube is installed from the official 1.6.10 complete release archive and checked against the SHA-256 recorded in SOURCE-LOCK.json. The release tag and source commit are pinned. below is built from the pinned v0.8.0 source commit. These are real affected upstream components, not emulations.

The original public walkthrough confirms that the supplied Tyler password is Webmail-only; Jacob's encrypted Webmail password is recovered from a real MariaDB-backed Roundcube session; Jacob's mailbox then discloses a separate SSH password; and below 0.8.0 has the vulnerable log-permission behavior. It identifies IMAP on loopback TCP/143 and SMTP on loopback TCP/587 but does not identify the original mail daemons. This reconstruction therefore uses real Dovecot and Postfix as compatible substitutes; it does not claim those were the original daemons.

The Jacob mailbox and separate SSH credentials follow the original public walkthrough. The mailbox password is stored in a genuine Roundcube Session and decrypted with the key in Roundcube's own configuration and its bundled bin/decrypt.sh; the distinct SSH password is delivered in Jacob's real inbox. The player must cross both boundaries in order.

## Runtime topology

- One Ubuntu 24.04 Docker image and one target container.
- Nginx TCP/80 reverse-proxies the official Roundcube PHP application through PHP-FPM.
- OpenSSH TCP/22 provides the Jacob account.
- Dovecot IMAP 127.0.0.1:143 and Postfix submission 127.0.0.1:587 are loopback-only.
- MariaDB is bound to 127.0.0.1.
- below 0.8.0 is compiled in a separate Rust/Clang build stage.
- Only TCP/22 and TCP/80 are exposed to the player. No extra target container, privileged mode, host PID, host mounts, Docker Socket, or container escape.

## Four Flag stages

| Stage | Player-visible location | Origin |
|---|---|---|
| Web RCE | Jacob's real Roundcube identity signature field | TryToPwn teaching extension |
| Mailbox access | A real migration receipt email in Jacob's INBOX | TryToPwn teaching extension |
| SSH User | /home/jacob/user.txt | Original HTB User boundary |
| Root | /root/root.txt | Original HTB Root boundary |

The Web and Mail checkpoints are explicitly documented as TryToPwn extensions; they are not represented as original HTB Flags. Four cumulative Challenge documents reuse the same immutable Flags. Each Challenge starts from a clean public Webmail entry and repeats all required earlier stages itself; no previous Challenge completion, session or filesystem state is assumed. The corresponding Writeups are generated from labs/outbound/writeup.md using labs/outbound/writeup-challenges.json.

## Build and local run

From the repository root:

    docker build --pull -t ttp-outbound:local -f labs/outbound/Dockerfile labs/outbound
    docker run --rm -d --name outbound -p 127.0.0.1:8080:80 -p 127.0.0.1:2222:22 ttp-outbound:local

Add 127.0.0.1 mail.outbound.test to the local hosts file and browse to http://mail.outbound.test:8080/. The initial Webmail account is tyler; its password is provided in the Challenge.

## Required CI acceptance

.github/workflows/outbound-lab.yml validates:

- immutable Flag release and Challenge answer consistency;
- the Lab writeup markers, Challenge mapping and all four generated Challenge Writeups;
- Bash syntax and Python syntax;
- single-image build, startup, health check and exposed-port boundary;
- ordinary Roundcube login, session persistence, identity settings save/reload, mailbox search, Sent folder, SMTP submission and SMTP-to-IMAP delivery;
- Flag initialization and intended ownership / permission boundaries as explicitly labelled engineering checks;
- the actual player-side CVE → Session decryption → mailbox → SSH → Root attack chain.

The full player-side attack chain is a mandatory CI step, not a separate optional check. The successful run is:

https://github.com/10010100111000/AttackBoxModule/actions/runs/47417084981

It records all of the following as PASS:

- Outbound Roundcube CVE-2025-49113 Web stage
- Outbound Roundcube Session password recovery
- Outbound Jacob Roundcube mailbox and mail Flag
- Outbound OpenSSH User stage
- Outbound below CVE-2025-27591 Root stage
- Outbound four-stage player-side attack chain

## Local reproduction of player-side acceptance

The same tests/attack_chain.py is used by CI and can be repeated locally. It uses the pinned public Roundcube PoC at commit ab06610d71c422baf52610387a61f5d48ab36ccb. The PoC repository does not declare a license, so its source is downloaded at test time and is not redistributed in this repository.

Run this against a disposable local target because the Root stage modifies /etc/passwd inside the target container.

Install attacker-side dependencies on a Linux Docker host:

    sudo apt-get update
    sudo apt-get install -y php-cli sshpass curl
    python3 -m venv /tmp/outbound-venv
    /tmp/outbound-venv/bin/pip install playwright==1.51.0
    /tmp/outbound-venv/bin/python -m playwright install chromium

Start the disposable target with a host callback route:

    docker run --rm -d --name outbound \
      --add-host=host.docker.internal:host-gateway \
      -p 127.0.0.1:8080:80 -p 127.0.0.1:2222:22 \
      ttp-outbound:local
    sudo sh -c 'echo "127.0.0.1 mail.outbound.test" >> /etc/hosts'
    curl -fsSLo /tmp/CVE-2025-49113.php \
      https://raw.githubusercontent.com/hakaioffsec/CVE-2025-49113-exploit/ab06610d71c422baf52610387a61f5d48ab36ccb/CVE-2025-49113.php
    php -l /tmp/CVE-2025-49113.php
    /tmp/outbound-venv/bin/python labs/outbound/tests/attack_chain.py \
      --base-url http://mail.outbound.test:8080 \
      --poc /tmp/CVE-2025-49113.php \
      --callback-port 18081 --ssh-port 2222

The helper verifies the four player-facing stages through the actual HTTP PoC, a callback from the compromised web process, Roundcube Session decryption, a browser login to Jacob's mailbox, a real SSH login and the below symlink-to-/etc/passwd Root technique. It compares the values received through those player paths with the immutable release manifest. It does not use docker exec, direct database reads from the attacker host, or mounted target files to claim Flag acquisition.

## CI evidence boundaries

tests/attack_chain.py is the player-side acceptance test. It must pass before the Lab can be treated as complete. tests/engineering_checks.py is separate and intentionally uses container-level access to verify seed files, Flag placement, ownership, modes and the initial below log-permission side effect. Those engineering checks are not counted as player exploitation.

The below Root test changes /etc/passwd; the CI target is disposable and is removed by the workflow cleanup step. Do not run the Root stage against a persistent or production container.
