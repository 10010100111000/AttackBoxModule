# Pandora upstream release archives and MySQL runtime packages

This directory contains the **original, unmodified** upstream archives used to build the Pandora Lab. They are committed as source inputs so Docker builds do not depend on SourceForge availability.

| Archive | Upstream release | SHA-256 |
|---|---|---|
| `pandorafms_console-7.0NG.742.tar.gz` | Pandora FMS 7.0NG.742, Console build PC191218 | `aed9252129e153e60ec421b82d4c7d5e6eadf1b666e2471f38bd84f2cae3e79c` |
| `pandorafms_server-7.0NG.742_FIX_PERL2020.tar.gz` | Pandora FMS 7.0NG.742_FIX_PERL2020, Server build 200103 | `e043ce647d2c2137b06f8a2c86bd10d4bf534b0b3269fd320f4a19bd562110fb` |

The Pandora hashes above are repeated in [SHA256SUMS](upstream/SHA256SUMS) and are checked before extraction by the Docker source stage.

## MySQL 5.7.42 runtime packages

The MySQL Community packages used by the runtime image are also stored locally so the Docker build does not contact the MySQL APT repository or a public keyserver.

| Package | Version | Repository |
|---|---|---|
| `mysql-community-server` | `5.7.42-1debian10` | [MySQL APT Repository: buster/mysql-5.7](https://repo.mysql.com/apt/debian/dists/buster/mysql-5.7/) |
| `mysql-community-client` | `5.7.42-1debian10` | same signed repository |
| `mysql-client` | `5.7.42-1debian10` | same signed repository |

The three `.deb` files and their SHA-256 manifest are in [mysql/](mysql/). The MySQL repository signing key is preserved at [keys/mysql-archive.gpg](keys/mysql-archive.gpg); its full fingerprint is `BCA43417C3B485DD128EC6D4B7B3B788A8D3785C`. The MySQL Community GPLv2 license text is preserved as `licenses/mysql-community-GPL-2.0.txt`; package-specific copyright and third-party notices remain intact inside the unmodified `.deb` archives. The Pandora Console and Server `COPYING` files remain alongside it. The one-time provenance workflow downloads the packages through APT only after validating the signed repository metadata and the signing-key fingerprint.

The Debian Buster archive remains the source for ordinary operating-system and PHP build dependencies; those are not copied wholesale into this Lab repository.

## Upstream locations

- [Console 7.0NG.742](https://sourceforge.net/projects/pandora/files/Pandora%20FMS%207.0NG/742/Tarball/pandorafms_console-7.0NG.742.tar.gz/)
- [Server 7.0NG.742_FIX_PERL2020](https://sourceforge.net/projects/pandora/files/Pandora%20FMS%207.0NG/742_FIX_PERL2020/Tarball/pandorafms_server-7.0NG.742_FIX_PERL2020.tar.gz/)
- Upstream source comparison commit: [2447514c414d873cfa398f27db76f589926b23d7](https://github.com/pandorafms/pandorafms/commit/2447514c414d873cfa398f27db76f589926b23d7)

## Licensing and notices

The historical 7.0NG.742 Community release is identified as GPLv2 on its SourceForge release page. The pinned upstream source tree also carries separate GPL version 2 `COPYING` files for Console and Server. The exact license files extracted from the release archives are kept in the sibling `licenses/` directory.

The archives are kept intact. Preserve all copyright, license, and third-party notices bundled inside them; do not strip or rewrite their contents. This note records the provenance of these specific historical community release packages and does not make a claim about the licensing of later Pandora FMS editions.

## Build policy

- The Docker build consumes the two Pandora FMS archives and the three MySQL Community `.deb` packages from this repository; it uses a read-only BuildKit bind mount so the `.deb` files do not remain in the final image layers.
- The ordinary 7.0NG.742 Server tarball is not vendored because it is comparison-only and is not a build input.
- SourceForge and the MySQL APT repository are used only by the one-time vendor-import workflow. Once committed, local and CI image builds use repository copies and perform SHA-256 verification without fetching Pandora or MySQL application packages from upstream.
