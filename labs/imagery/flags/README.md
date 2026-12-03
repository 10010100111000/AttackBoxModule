# Imagery release Flags

The 1.0.0 release contains three distinct Flags:

- **Web** — a TryToPwn teaching extension stored in an existing administrator-only audit report. It validates the stored-XSS and administrator-session boundary; it is not an original HTB flag.
- **User** — the original local `mark` account Flag at `/home/mark/user.txt`.
- **Root** — the original system administrator Flag at `/root/root.txt`.

Use `python3 scripts/generate_imagery_release.py --version 1.0.0` from the repository root to reuse the immutable manifest and synchronize all three target seeds and Challenge answer sets. Startup never generates or rotates Flag values.
