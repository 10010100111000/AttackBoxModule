# Conversor Flag seeds

Release manifests are immutable per version. Release `0.2.0` activates three stages:
- `web`: `/var/www/conversor.htb/web.txt`
- `user`: `/home/labuser/user.txt`
- `root`: `/root/root.txt`

Run `python3 scripts/generate_conversor_release.py --version 0.2.0` to reuse the manifest and synchronize all three image seeds and Challenge answers.
