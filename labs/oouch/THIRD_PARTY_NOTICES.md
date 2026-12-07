# Oouch third-party notices

The Lab installs the following components from their upstream Python or Debian package distributions. It does not vendor their source trees. This is a list of the major runtime components, not a complete direct/transitive SBOM. All Python and Debian dependencies retain their own license and copyright notices in package metadata and under `/usr/share/doc` in the built image.

| Component | Version used or compatibility pin | License | Upstream |
|---|---|---|---|
| Python | 3.6.15 | PSF-2.0 | https://www.python.org/ |
| Flask | 1.0.2 | BSD-3-Clause | https://github.com/pallets/flask |
| Django | 2.2.28 | BSD-3-Clause | https://github.com/django/django |
| Django OAuth Toolkit | 1.2.0 | BSD | https://github.com/jazzband/django-oauth-toolkit |
| uWSGI | 2.0.17.1 | GPL-2.0-or-later | https://github.com/unbit/uwsgi |
| Nginx | 1.14.2 (Debian Buster security package revision) | BSD-2-Clause | https://nginx.org/ |
| OpenSSH | 7.9p1 (Debian Buster security package revision) | BSD-style and ISC-style notices | https://github.com/openssh/openssh-portable |
| vsftpd | Debian Buster package; exact version not source-verified | GPL-2.0-only | https://security.appspot.com/vsftpd.html |
| MariaDB Server | Debian Buster 10.3 package | GPL-2.0-only | https://mariadb.org/ |
| D-Bus | Debian Buster package | AFL-2.1 OR GPL-2.0-or-later | https://gitlab.freedesktop.org/dbus/dbus |
| libsystemd | Debian Buster package | LGPL-2.1-or-later | https://github.com/systemd/systemd |
| Requests | 2.20.1 | Apache-2.0 | https://github.com/psf/requests |

The exact original Oouch application source was not found in the public sources reviewed. Consumer and Authorization application code, templates and the small static stylesheets in this Lab are original reconstructions of the documented behavior. No third-party website theme, template bundle, image pack or complete application source was copied.

The original machine's component versions are not all documented by primary sources. Django 2.2.28 and Django OAuth Toolkit 1.2.0 are compatibility reconstruction pins, not claims about the original server. The vsftpd and MariaDB package versions are supplied by the Debian Buster archive used for the historical runtime image.
