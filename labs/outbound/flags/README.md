# Outbound Flag releases

Flags are fixed during PR preparation and are versioned in `releases/<version>.json`.
The runtime only consumes the four seed files copied into the target image; it never generates or rotates values.

| Key | Player-visible location | Stage |
|---|---|---|
| `web` | Jacob's Roundcube `identities.signature` field | Authenticated Web RCE checkpoint (TryToPwn extension) |
| `mail` | Jacob's real INBOX migration receipt | Mailbox access checkpoint (TryToPwn extension) |
| `user` | `/home/jacob/user.txt` | SSH user |
| `root` | `/root/root.txt` | below local privilege escalation |

Run `python3 labs/outbound/scripts/generate_outbound_release.py --version 0.1.0 --check` from the repository root to verify the release manifest, image seeds and all progressive Challenge answers. Do not print Flag values in CI logs.
