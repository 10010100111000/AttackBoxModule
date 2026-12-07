# Third-party notices

This Lab packages or installs the following upstream components:

- Camaleon CMS 2.9.0 — MIT License. Source: https://github.com/owen2345/camaleon-cms/tree/2.9.0
- MinIO Server RELEASE.2025-09-07T16-13-09Z — GNU AGPL-3.0. Source: https://github.com/minio/minio/tree/RELEASE.2025-09-07T16-13-09Z
- MinIO Client RELEASE.2025-08-13T08-35-41Z — GNU AGPL-3.0. Source: https://github.com/minio/mc/tree/RELEASE.2025-08-13T08-35-41Z
- Facter 4.10.0 — Apache-2.0. Source: https://github.com/puppetlabs/facter/tree/4.10.0
- Nginx 1.26.3 — BSD-2-Clause. Binary base image: nginx:1.26.3-bookworm
- OpenSSH 9.9p1 — BSD-style license. Source: https://cdn.openbsd.org/pub/OpenBSD/OpenSSH/portable/openssh-9.9p1.tar.gz

MinIO server and client binaries are fetched from their upstream GitHub release assets and checked against the SHA-256 sidecar published for each release. The OpenSSH source archive is checked against the SHA-256 value published in upstream release notes.

## License texts and source availability

License texts are included in `licenses/`:

- `licenses/AGPL-3.0-MinIO.txt` — MinIO Server and MinIO Client.
- `licenses/Apache-2.0-Facter.txt` — Facter.
- `licenses/MIT-Camaleon-CMS.txt` — Camaleon CMS.

MinIO Server and MinIO Client are distributed under AGPL-3.0. The corresponding complete source is available at the exact upstream revisions used by this Lab: https://github.com/minio/minio/tree/07c3a429bfed433e49018cb0f78a52145d4bedeb and https://github.com/minio/mc/tree/7394ce0dd2a80935aded936b09fa12cbb3cb8096. These source revisions are unmodified; this Lab downloads the official release binaries and verifies their published SHA-256 sidecars. Retain these source and license references with any image redistribution and satisfy AGPL-3.0 requirements for the distribution method.
