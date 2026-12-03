# Health Flag seeds

The release generator creates a versioned manifest and writes three image seeds:
- `web.txt`: stored in the real Gogs `user.description` field for `susanne`; retrieved through a UNION query that places this column into the vulnerable API's `username` result.
- `user.txt`: baked at `/home/susanne/user.txt`.
- `root.txt`: baked at `/root/root.txt`.

Run `python3 scripts/generate_health_release.py --version 0.1.0` before building the Docker image. Do not add manually invented or runtime-randomized Flag values.
