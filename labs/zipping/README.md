# Zipping — Web-only reconstruction

**Status: three-Challenge Web-only reconstruction.** Historical single-instance business and three-Flag E2E passed ([run](https://github.com/10010100111000/AttackBoxModule/actions/runs/47201886289)); audit-branch acceptance is being upgraded to verify each Challenge on its own fresh target. This is not an official Hack The Box image or a copy of the unavailable original private source.

## Exploit route and source fidelity

The reconstructed target preserves the observable Web path from the retired HTB Zipping machine:

1. A watch storefront and careers form accept ZIP archives holding a single PDF.
2. Real PHP ZipArchive validates the entry and the native Info-ZIP unzip extractor retains Unix symlink metadata. The resulting symlink is moved to the Apache-served uploads directory and can disclose server-side source files.
3. Real PHP source contains the flawed multiline regex check, followed by an unsafe PDO query against real MariaDB.
4. A newline can bypass the regex. Actual UNION SQL injection, a MariaDB account with FILE privilege and an unrestricted secure_file_priv allow writing PHP through SELECT INTO OUTFILE.
5. The existing shop page includes a file ending in .php after file_exists check. Including the database-written file executes code as ordinary www-data, which is the Web-only success target.

No SSH, sudo, Linux root, shared-object injection, or extra Docker Capability is required. One target image supports three independent Challenges and three different Flag locations: `flag01` is a real application configuration token in `site/shop/config.php` (obtained through the ZIP symlink source-disclosure path); `flag02` is a record in the real MariaDB `internal_notes` table (obtained through SQL injection); `flag03` remains `/home/rektsu/user.txt` (obtained after FILE write + LFI command execution). CI generates the three versioned Flags and synchronizes the PHP config, SQL seed, execution-stage file and three Challenge answers. No runtime Flag injection is used.

The original private PHP source and theme assets are not available. Functionality and vulnerable primitives are reconstructed from publicly verified writeups and official machine synopsis, while product data and visual style are independently authored. No fake parser or simulated file-read endpoint is used.

## Normal watch-store functionality

The original watch storefront supports shopping cart and order placement, but the initial reconstruction only displayed a catalog and product details. This revision preserves the existing vulnerable `/shop/index.php?page=product&id=...` and normal resumes route, while adding real session-backed cart quantity management and a database-backed order-request checkout flow. The cart supports add, quantity update and removal. Submitting checkout writes an `orders` row and individual `order_items` into **MariaDB**; the buyer receives an unguessable receipt token and can revisit the order status. No actual payment provider or shipment is simulated. The cart, checkout and receipt are standalone PHP pages, not fake placeholder links. Additional database write privileges are scoped to the two new order tables; the original shop account's SQL injection, MariaDB FILE rights, Flag tables and upload/LFI paths are preserved. The original theme also contains dead section anchors and a non-working Contact form; this reconstruction does not turn those into invented business systems. Its navigation points to the working storefront, cart and Careers flow.

The normal-business acceptance also uploads a regular one-PDF ZIP through Careers, checks that the published PDF can be opened, rejects a non-PDF archive, exercises cart add/update/remove, completes an order request, revisits its receipt and verifies that checkout clears the session cart.

Original machine's cart/order functionality is documented at [0xdf](https://0xdf.gitlab.io/2024/01/13/htb-zipping.html) and [Jacob Krell](https://jacobkrell.com/writeups/ctf-writeups/htb-machines/zipping). Photographs and exact branding are not the point of reconstruction; functional business workflows matter.

## Challenge set

- **Archive Exposure** — `file-security`: ZIP Unix symlink and application configuration disclosure; Flag 01 is stored in the real PHP configuration file.
- **Broken Query** — `sql-injection`: newline filter bypass and MariaDB UNION enumeration; Flag 02 is stored in a real, non-rendered application database table.
- **File to Execution** — `integrated`: MariaDB FILE write plus the existing PHP LFI include; Flag 03 proves execution as `www-data`.

All three Challenges map to `lab: zipping` and share exactly one target image and one running target instance. They have independent answers and can be assigned separately by the platform.

## Challenge and Writeup structure

The three player-facing Challenges share one target image but have separate objectives and Flags:

- Archive Exposure covers the Careers archive-processing workflow.
- Broken Query covers the product-detail data query.
- File to Execution covers the SQL-to-file-to-page-loading chain and can be started from the public storefront; it does not require the other two Challenge Flags.

The complete technical explanation lives in `labs/zipping/writeup.md`. `labs/zipping/writeup-challenges.json` maps each Challenge slug to its relevant stage. The three `challenges/*/writeup.md` files are generated from that master source; do not edit the derived files independently.

Regenerate or verify them with:

```bash
python3 scripts/sync_challenge_writeups.py --lab zipping
python3 scripts/sync_challenge_writeups.py --lab zipping --check
```

The Zipping E2E runs the `--check` command to prevent drift between the Lab master and the learner-facing Challenge writeups.

## Build and local run

```bash
docker build -t ttp-zipping:local -f labs/zipping/Dockerfile labs/zipping
docker run -d --name zipping-local --security-opt no-new-privileges --memory 1g --cpus 1.5 --pids-limit 240 -p 127.0.0.1:8080:8080 ttp-zipping:local
docker inspect -f '{{.State.Health.Status}}' zipping-local
```

The image contains real Apache mod_php, MariaDB and Info-ZIP unzip in one Debian Bookworm container, with database listening only inside container localhost. No Ubuntu, systemd, Docker socket, host volumes, or special capabilities. Image and memory figures require actual CI measurements.

## Test gate

The audit-branch E2E builds one target image and a disposable HTTP-only Python client, then creates three fresh target containers in sequence. Archive Exposure independently retrieves Flag 01 from the actual PHP config through a genuine ZIP Unix symlink; Broken Query independently retrieves Flag 02 from the real internal_notes MariaDB table through the newline-bypass UNION query; File to Execution independently performs the newline-bypass SQL injection, native MariaDB FILE write and actual PHP LFI execution as www-data to retrieve Flag 03. The test client uses the upstream Python image temporarily; it is never built as a project image or published. Only the Zipping target image is a deliverable. Worker deployment and platform grading are outside this repository-side acceptance.

References:
- https://www.hackthebox.com/machines/zipping
- https://0xdf.gitlab.io/2024/01/13/htb-zipping.html
- https://www.youtube.com/watch?v=C78yku9WC0o

## Extractor divergence from the original

The 2023 HTB machine used native p7zip `7z e`. Debian Bookworm's p7zip rewrites absolute symlink targets under the extraction directory, so this reconstruction uses genuine Info-ZIP `unzip -j -o`, which restores the archived absolute Unix symlink. The same PHP `ZipArchive` single-PDF check and Apache-served upload remain. This is a real unsafe archive-extraction path, not a simulated file-read endpoint, but the extractor differs from the original HTB machine; retain this disclosure in release notes.

## Historical single-Flag CI evidence

- [Independent Web full-chain CI: PASS](https://github.com/10010100111000/AttackBoxModule/actions/runs/45471673982)
- Both fresh target instances were solved by a separate HTTP-only Python attacker. Proven route: native ZIP symlink extraction, source disclosure, regex rejection and newline bypass, real MariaDB UNION with FILE, PHP LFI executing `id` as `www-data`, and per-instance Web Flag recovery.
- Target image measured **123,275,493 bytes** (about 117.6 MiB); instance memory **92.38 MiB** and **92.29 MiB** respectively. Default Docker capabilities only, no CapAdd, no privileged mode or host mounts.
- Successful lab CI does not imply production Worker deployment or Web scoring integration.
