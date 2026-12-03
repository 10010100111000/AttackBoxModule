# Perfection — single-container HTB Linux Lab

**Status: full-chain E2E passed on the latest PR head; ready for review.**

Latest acceptance: [GitHub Actions #47165741649](https://github.com/10010100111000/AttackBoxModule/actions/runs/47165741649).

## Source and fidelity

- Reference: [HTB Perfection](https://www.hackthebox.com/machines/perfection), Linux / Easy.
- Primary technical reference: [0xdf — HTB Perfection](https://0xdf.gitlab.io/2024/07/06/htb-perfection.html). The original application's relevant main.rb is reconstructed from the complete Beyond Root source listing.
- The original Sinatra application was not found as a standalone upstream repository. The Ruby routes and vulnerable template construction follow the published source listing. The ordinary Home/About pages are functional reconstructions, not claimed as pixel-identical original assets.
- The Lab preserves the actual /weighted-grade and /weighted-grade-calc routes, five grade/category/weight fields, original regex allowlist, dynamic ERB interpolation and result(binding) behavior.
- This is an application-level Ruby ERB SSTI. No unrelated CVE or fake execution endpoint is added.

## One-target topology

~~~
One Linux Docker target
  TCP/80  Nginx -> Sinatra / WEBrick on 127.0.0.1:3000
  TCP/22  OpenSSH -> susan
  Local    /var/mail/susan
           /home/susan/Migration/pupilpath_credentials.db
           /home/susan/user.txt
           /root/root.txt
~~~

No Chromium, browser bot, second target container, Docker-in-Docker or Worker changes are required.

## Challenge and Flag mapping

Two Challenges share one target image:

- **Weighted Grades — Web Security:** the actual ERB template injection obtains the User Flag as the Sinatra process account susan.
- **From Susan to Root — Linux Privilege Escalation:** reuses the same User Flag and continues through the local password policy, SQLite SHA-256 record, Hashcat mask recovery, SSH and sudo to the Root Flag.

The first foothold already runs as the ordinary user. There is no artificial separate Web service account or extra Web Flag.

| Stage | In-image location | Access |
|---|---|---|
| User | /home/susan/user.txt | susan |
| Root | /root/root.txt | root |

Flags are static, versioned and baked into the image. The generator synchronizes the release Manifest, image seeds and all Challenge quiz.answer values. The target does not generate Flags at startup.

## Ordinary application routes

| Page / action | Route | Expected normal behavior | Verification |
|---|---|---|---|
| Home | GET / | Landing page and navigation | Dedicated HTTP acceptance |
| About | GET /about | Ordinary company information page | Dedicated HTTP acceptance |
| Calculator | GET /weighted-grade | Five category / grade / weight rows | Dedicated HTTP acceptance |
| Calculate | POST /weighted-grade-calc | Validate five fields and return weighted grade | Dedicated HTTP acceptance |
| Invalid total | POST /weighted-grade-calc | Explain that weights must total 100 | Dedicated HTTP acceptance |
| CSS | GET /css/style.css | Serve local page styling | Dedicated HTTP acceptance |

## Runtime and account data

- Ubuntu 22.04, Ruby 3.0.x, Sinatra, WEBrick, Nginx, OpenSSH, SQLite and sudo.
- Sinatra runs as susan (UID 1001), matching the original process identity.
- The mail spool discloses the original policy structure: first name, first name backwards, then an integer between 1 and 1,000,000,000.
- The SQLite database contains the five documented user records and SHA-256 hashes. The Susan row uses a valid short policy-conforming CI fixture so the CPU-only Hashcat test completes quickly; the other four published hashes are retained. This difference is explicitly recorded in source-lock.json.
- Susan is in the ordinary Ubuntu sudo group. No NOPASSWD rule or custom root helper is added.

## Latest-main revalidation

The branch is based on the latest main commit `35cbd1998ad08cf1b6e5e6c13bb310e4f5160305`. The full HTTP -> Hashcat -> SSH -> sudo attack chain passed again on PR head `1ac77bee22093b6b1b63cc116b4990243f7ad82f` in [CI #47165741649](https://github.com/10010100111000/AttackBoxModule/actions/runs/47165741649). The run also regenerated the Lab skill coverage report and inventory on the PR branch.

## Acceptance boundary

The workflow builds and starts one target container, checks all ordinary pages and calculator behavior, obtains the User Flag through the real HTTP ERB injection, reads the actual mail and SQLite data through that same injection, cracks the SHA-256 value with Hashcat's incremental digit mask, authenticates to the real SSH daemon, and obtains the Root Flag through sudo.

The attack client uses only HTTP and SSH. It does not use docker exec, target filesystem mounts, direct target database access or test-only endpoints. Hashcat, PoCL, the OpenCL ICD loader and sshpass are installed only on the disposable CI runner; none are included in the target image. Latest dedicated full-chain acceptance: [GitHub Actions #47165741649](https://github.com/10010100111000/AttackBoxModule/actions/runs/47165741649) — PASS. The single target image is **68,073,259 bytes** (about 64.9 MiB); after restart and health recovery, the container used **42.93 MiB** and **11 PIDs** at the CI snapshot. This is a CI-runner measurement, not a production Worker benchmark.
