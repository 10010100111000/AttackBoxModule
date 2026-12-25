# Reset
TryToPwn reconstruction of HTB Reset (Linux).

- Ubuntu 22.04, Apache/PHP/SQLite, OpenSSH and netkit R-services.
- TCP ports 22, 80, 512, 513, 514.
- Web hostname: reset.trytopwn.test.
- HTB User Flag: /home/sadm/user.txt.
- HTB Root Flag: /root/root_279e22f8.txt.

Build from this directory with `docker build -t ttp-reset .`. The target and attacker images use a digest-pinned Ubuntu Jammy base, a fixed Ubuntu archive snapshot and explicit direct-package locks; see `apt-packages.lock`, `tests/attacker-packages.lock` and SOURCE-LOCK.md.

The original full PHP project was not found as a public repository. reset_password.php follows a published source listing; the vulnerable dashboard.php block follows 0xdf's Beyond Root source. index.php and remaining presentation are reconstructed from screenshots and observed behavior. See SOURCE-LOCK.md.

The original HTB machine has User and Root flags. TryToPwn adds an authenticated dashboard maintenance reference as a separate Web-stage teaching checkpoint; this is not claimed to be an original HTB feature.

`challenges/reset-web/Admin Login.md` is the Web-stage entry for this same lab; `challenges/reset/Reset.md` is the complete attack chain. Both use `lab: reset` and the same Docker target. `reset-web` is a curriculum entry, not a second machine.
