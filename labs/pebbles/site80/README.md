# PG Pebbles: initial HTTP 80 page

The port 80 Pebbles login is an **independently authored behavioral approximation**, not a copy of the OffSec HTML/CSS. Its normal login failure and session behavior are implemented in PHP. The original page assets are not available; pixel-perfect fidelity is not claimed.

The actual ZoneMinder 1.29.0 web application is taken from the historical Ubuntu package. Apache serves the genuine app under the unlinked `/zm/` route on **80, 3305 and 8080**. The 3305 root uses the stock Ubuntu Apache page. Apache serves 8080 and reverse-proxies the real Tomcat 9.0.30 root from local-only 18080.

Files:
- `public/index.php`, `public/style.css`: authored login approximation, without injected vulnerability
- `tests/router.php`, `tests/smoke.sh`: standalone PHP smoke tests for CSS, rejected credentials, configured login, session persistence and logout; test credentials are not shipped in the image; `/zm/` is absent only in this isolated PHP-only test
- `../config/apache-pebbles.conf`: installed Apache configuration for all three listeners

This is not an official PG image or a claim of exact visual replication. No lookalike ZoneMinder or artificial vulnerable endpoint is used.

Original sources and research:
- https://www.juannemina.com/writeups/pebbles-proving-grounds/
- https://walkthroughs.cyanidesecurity.com/proving-grounds/pebbles
- https://github.com/ZoneMinder/zoneminder/tree/v1.29.0
- [Full reconstruction record](../RECONSTRUCTION.md)
