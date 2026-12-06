import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = os.environ.get("CAPTION_DB", "/var/lib/caption/portal.db")
FLAG_DIR = Path(os.environ.get("CAPTION_FLAG_DIR", "/opt/caption/flags"))
LOG_DIR = Path("/home/margo/logs")


def read_flag(name):
    return (FLAG_DIR / (name + ".txt")).read_text(encoding="utf-8").strip()


def main():
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    for folder in ("ssh_logs", "fw_logs", "zk_logs", "hadoop_logs"):
        (LOG_DIR / folder).mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS firewalls (
            id INTEGER PRIMARY KEY, hostname TEXT NOT NULL, site TEXT NOT NULL,
            model TEXT NOT NULL, firmware TEXT NOT NULL, status TEXT NOT NULL,
            policy_count INTEGER NOT NULL, last_checkin TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS routers (
            id INTEGER PRIMARY KEY, hostname TEXT NOT NULL, site TEXT NOT NULL,
            model TEXT NOT NULL, status TEXT NOT NULL, uptime TEXT NOT NULL,
            last_checkin TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS support_tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT NOT NULL,
            subject TEXT NOT NULL, message TEXT NOT NULL, status TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS audit_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT NOT NULL,
            actor TEXT NOT NULL, action TEXT NOT NULL, object_name TEXT NOT NULL,
            details TEXT NOT NULL
        );
    """)
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    if conn.execute("SELECT COUNT(*) FROM firewalls").fetchone()[0] == 0:
        conn.executemany(
            "INSERT INTO firewalls VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            [
                (1, "fw-sao-01", "Sao Paulo", "FortiGate 100F", "7.2.5", "Online", 42, now),
                (2, "fw-sao-02", "Sao Paulo", "FortiGate 80F", "7.2.4", "Online", 31, now),
                (3, "fw-lon-01", "London", "PA-440", "11.0.2", "Online", 28, now),
                (4, "fw-nyc-01", "New York", "FortiGate 100F", "7.2.5", "Maintenance", 36, now),
                (5, "fw-fra-01", "Frankfurt", "PA-440", "11.0.1", "Online", 19, now),
            ],
        )
    if conn.execute("SELECT COUNT(*) FROM routers").fetchone()[0] == 0:
        conn.executemany(
            "INSERT INTO routers VALUES (?, ?, ?, ?, ?, ?, ?)",
            [
                (1, "rtr-sao-core-01", "Sao Paulo", "Cisco Catalyst 8300", "Online", "84 days", now),
                (2, "rtr-lon-edge-01", "London", "Juniper SRX320", "Online", "36 days", now),
                (3, "rtr-nyc-edge-01", "New York", "Cisco ISR 4331", "Degraded", "12 days", now),
                (4, "rtr-fra-core-01", "Frankfurt", "Juniper MX204", "Online", "121 days", now),
            ],
        )
    if conn.execute("SELECT COUNT(*) FROM audit_events").fetchone()[0] == 0:
        conn.executemany(
            "INSERT INTO audit_events VALUES (NULL, ?, ?, ?, ?, ?)",
            [
                (now, "admin", "policy.publish", "fw-sao-01", "Published baseline policy set."),
                (now, "margo", "inventory.sync", "fw-lon-01", "Device inventory synchronized."),
                (now, "admin", "change.approved", "fw-nyc-01", "Approved scheduled maintenance window."),
            ],
        )

    # TTP teaching checkpoint stored in the real supervisor audit workflow.
    web_flag = read_flag("web")
    conn.execute(
        "DELETE FROM audit_events WHERE action = 'audit.checkpoint' AND object_name = 'network-review'"
    )
    conn.execute(
        "INSERT INTO audit_events VALUES (NULL, ?, ?, ?, ?, ?)",
        (now, "admin", "audit.checkpoint", "network-review", "Review checkpoint: " + web_flag),
    )
    conn.commit()

    proxy_flag = read_flag("proxy")
    log_files = {
        "ssh_logs/auth.log": (
            "Mar  6 09:16:59 caption sshd[1619]: Accepted publickey for margo from 10.10.15.13 "
            "port 35916 ssh2: ECDSA SHA256:caption-key-fingerprint\n"
            "Mar  6 09:17:38 caption sshd[1619]: pam_unix(sshd:session): session closed for user margo\n"
            "Caption audit checkpoint: " + proxy_flag + "\n"
        ),
        "ssh_logs/syslog": (
            "Mar  6 09:01:17 caption sshd[991]: Server listening on 0.0.0.0 port 22.\n"
            "Mar  6 09:01:17 caption sshd[991]: Server listening on :: port 22.\n"
        ),
        "fw_logs/firewall.log": (
            "2024-09-13T16:20:00Z fw-sao-01 baseline policy published\n"
            "2024-09-14T08:05:00Z fw-nyc-01 maintenance window approved\n"
        ),
        "zk_logs/zookeeper.log": (
            "2024-09-14T06:11:00Z zk-quorum-01 leader election completed\n"
            "2024-09-14T06:22:00Z zk-quorum-02 follower synchronized\n"
        ),
        "hadoop_logs/hadoop.log": (
            "2024-09-14T07:11:00Z namenode-01 safe mode disabled\n"
            "2024-09-14T07:22:00Z datanode-02 block report completed\n"
        ),
    }
    for relative, content in log_files.items():
        path = LOG_DIR / relative
        if not path.exists():
            path.write_text(content, encoding="utf-8")
    conn.close()


if __name__ == "__main__":
    main()
