# Cat source provenance

- Machine: Hack The Box Cat, Linux, Medium, released 2025-02-01.
- Original machine page: https://www.hackthebox.com/machines/cat
- Primary technical walkthrough and recovered private-repository evidence: https://0xdf.gitlab.io/2025/07/05/htb-cat.html
- Recovered public PHP application mirror: https://github.com/Virgula0/htb-writeups/tree/c4aad61b74deadb656d6081b5107d1582c6cb9a6/CAT/cat-site
- Upstream Gitea release: https://github.com/go-gitea/gitea/releases/tag/v1.22.0
- Relevant advisory: https://www.cve.org/CVERecord?id=CVE-2024-6886
- Chart.js dependency: https://github.com/chartjs/Chart.js/tree/v2.9.4

The public PHP pages, stylesheet and cat image assets are copied from the cited source mirror at the pinned commit. The target is an independent reconstruction, not the official HTB VM.

The private Employee Management repository was not publicly available as source. The recovered README and Basic Auth index.php are reproduced from the public walkthrough evidence. The file list is also preserved; dashboard.php, logout.php and style.css are reconstructed as a small functional employee-task prototype. Chart.js 2.9.4 is an upstream library and its MIT notice is retained in THIRD-PARTY-NOTICES.md. These reconstructed files are not claimed to be byte-for-byte copies of the original private repository.
