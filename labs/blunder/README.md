# Blunder — initial upstream implementation

**Status:** development branch; build / site-function CI not yet verified; **not a completed Lab**.

Upstream machine: [HTB Blunder](https://www.hackthebox.com/machines/blunder) (Linux / Easy, released 2020-05-30).

Source: [bludit/bludit](https://github.com/bludit/bludit), tag `3.9.2`, commit `b1fc6cd0be012c038af7ad83ed2209bf7e976f88`. MIT license, retain upstream source and license. The entire CMS is copied into an Apache/PHP image, with `mod_rewrite` and Bludit's original `.htaccess`. Bludit stores data as files; no SQL database service or Chromium is required.

## Development run

```sh
docker build -t blunder:dev ./labs/blunder
docker run --rm -d --name blunder-dev -p 127.0.0.1:18081:80 -e BLUDIT_ADMIN_PASSWORD='change-me-to-a-long-local-password' blunder:dev
docker inspect -f '{{.State.Health.Status}}' blunder-dev
```

Visit `http://127.0.0.1:18081/` and `/admin/login`. Installer runs locally on first boot, then Apache serves the original CMS. The development password is **not a flag**.

## Evidence and remaining work

- Official machine synopsis describes Bludit 3.9.2, login throttling bypass, authenticated upload, a second 3.10.0a installation, a local account and an old sudo RunAs flaw.
- Original machine content, authenticated admin, second installation, Linux users/permissions, and challenge objectives are **not yet reproduced**. Current build only starts the real original CMS.
- No user/root Flag or Challenge JSON has been invented. Later Flag values must be generated during CI, versioned, and synchronized with quiz answers under repository rules.
- Validate normal public navigation, login, article and image management, and the site appearance against references. Do not substitute fake endpoints.
- No Worker changes and no GHCR publication until CI and readiness gates are met.

References:
- https://www.hackthebox.com/machines/blunder
- https://0xdf.gitlab.io/2020/10/17/htb-blunder.html
- https://github.com/bludit/bludit/tree/3.9.2

## Acceptance gates

- [ ] Build and health check with upstream 3.9.2
- [ ] Validate real admin login and normal CMS routes
- [ ] Reconstruct the public blog with nontrivial content
- [ ] Assess original Web/User/Root stages against source and current container
- [ ] Synchronize Challenge JSON, Lab catalogue and CI-generated Flags
- [ ] Confirm runtime memory, image size and shutdown behavior
