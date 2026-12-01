# HTB / OffSec PG Linux Machines 总索引

> 这是 TryToPwn 的研究工作索引，不是 HTB 或 OffSec 官方完整目录。HTB 数据来自公开社区 Writeup 数据集 `momenbasel/htb-writeups` 的 `0xdf-htb-machines.json` 快照；PG 数据来自多个公开社区 walkthrough 仓库。状态只表示在 AttackBoxModule 当前 main / 研究分支中的记录情况，不等于复现验收。

## HTB Linux 基线盘点

- 数据集总机器数：500（含 Linux 与 Windows）。
- Linux 机器：340。
- 已有 Lab 目录：24。
- 已在候选库出现：104。
- 尚未逐台审查：212。

| 难度 | Linux 总数 | 已有 Lab | 候选库已有记录 | 待逐台审查 |
|---|---:|---:|---:|---:|
| Easy | 107 | 18 | 30 | 59 |
| Medium | 125 | 4 | 29 | 92 |
| Hard | 75 | 2 | 27 | 46 |
| Insane | 33 | 0 | 18 | 15 |

### 状态解释

- **已有 Lab**：`AttackBoxModule/labs/` 中存在同名 Lab 目录；需要再核对当前完成状态和实际来源。
- **候选库已有记录**：机器名称已出现在 `WEB_MACHINE_CANDIDATE_CATALOG.md`；不代表已完成源码/Writeup 深审。
- **待逐台审查**：当前候选库没有对应机器记录，也没有同名现有 Lab。

### 重要限制

- HTB 340 是该社区索引快照中的 Linux 条目数，不是 HTB 官方所有历史/当前 Linux Machines 的最终总数。
- 机器在官方平台是否仍 Active、是否退休、是否能访问原镜像，应在进入正式设计时再次核实。
- 同名 Lab 的存在不代表当前产品一定复刻了 HTB 原题；需结合 Lab README、来源字段和 Challenge 映射核实。
- 技术标签只作为检索线索，不等于已验证攻击链。

## HTB Linux 逐台索引

| 难度 | 机器 | 发布日期 | 研究状态 | 主要标签（索引） | Writeup |
|---|---|---|---|---|---|
| Easy | **Academy** | 07 Nov 2020 | 候选库已有记录 | ubuntu, php, laravel, vhosts, gobuster | [0xdf](https://0xdf.gitlab.io/2021/02/27/htb-academy.html) |
| Easy | **Admirer** | 02 May 2020 | 候选库已有记录 | debian, gobuster, robots-text, source-code, adminer | [0xdf](https://0xdf.gitlab.io/2020/09/26/htb-admirer.html) |
| Easy | **Alert** | 23 Nov 2024 | 已有Lab | ffuf, subdomain, markdown-to-html, feroxbuster, html-injection | [0xdf](https://0xdf.gitlab.io/2025/03/22/htb-alert.html) |
| Easy | **Analytics** | 07 Oct 2023 | 候选库已有记录 | ffuf, subdomain, feroxbuster, metabase, cve-2023-38646 | [0xdf](https://0xdf.gitlab.io/2024/03/23/htb-analytics.html) |
| Easy | **Antique** | 27 Sep 2021 | 待逐台审查 | printer, jetdirect, telnet, python, snmp | [0xdf](https://0xdf.gitlab.io/2022/05/03/htb-antique.html) |
| Easy | **Armageddon** | 27 Mar 2021 | 待逐台审查 | ubuntu, drupal, drupalgeddon2, searchsploit, webshell | [0xdf](https://0xdf.gitlab.io/2021/07/24/htb-armageddon.html) |
| Easy | **Artificial** | 21 Jun 2025 | 待逐台审查 | ubuntu, tensorflow, feroxbuster, deserialization, crackstation | [0xdf](https://0xdf.gitlab.io/2025/10/25/htb-artificial.html) |
| Easy | **Backdoor** | 20 Nov 2021 | 待逐台审查 | wordpress, wpscan, feroxbuster, exploit-db, directory-traversal | [0xdf](https://0xdf.gitlab.io/2022/04/23/htb-backdoor.html) |
| Easy | **Bank** | 16 Jun 2017 | 候选库已有记录 | vhosts, dns, dig, zone-transfer, wfuzz | [0xdf](https://0xdf.gitlab.io/2020/07/07/htb-bank.html) |
| Easy | **Bashed** | 09 Dec 2017 | 已有Lab | php, sudo, cron, oscp-like-v1 | [0xdf](https://0xdf.gitlab.io/2018/04/29/htb-bashed.html) |
| Easy | **Beep** | 15 Mar 2017 | 待逐台审查 | elastix, pbx, dirsearch, searchsploit, lfi | [0xdf](https://0xdf.gitlab.io/2021/02/23/htb-beep.html) |
| Easy | **Bizness** | 06 Jan 2024 | 待逐台审查 | debian, ofbiz, feroxbuster, cve-2023-49070, ysoserial | [0xdf](https://0xdf.gitlab.io/2024/05/25/htb-bizness.html) |
| Easy | **Blocky** | 21 Jul 2017 | 候选库已有记录 | wordpress, java, java-jar, decompile, jd-gui | [0xdf](https://0xdf.gitlab.io/2020/06/30/htb-blocky.html) |
| Easy | **Blunder** | 30 May 2020 | 待逐台审查 | ubuntu, bludit, cms, searchsploit, github | [0xdf](https://0xdf.gitlab.io/2020/10/17/htb-blunder.html) |
| Easy | **BoardLight** | 25 May 2024 | 候选库已有记录 | apache, ubuntu, feroxbuster, ffuf, subdomain | [0xdf](https://0xdf.gitlab.io/2024/09/28/htb-boardlight.html) |
| Easy | **BountyHunter** | 24 Jul 2021 | 已有Lab | xxe, feroxbuster, decoder, python, credentials | [0xdf](https://0xdf.gitlab.io/2021/11/20/htb-bountyhunter.html) |
| Easy | **Broker** | 09 Nov 2023 | 候选库已有记录 | ubuntu, activemq, cve-2023-46604, deserialization, java | [0xdf](https://0xdf.gitlab.io/2023/11/09/htb-broker.html) |
| Easy | **Busqueda** | 08 Apr 2023 | 待逐台审查 | flask, ubuntu, searchor, feroxbuster, python-eval | [0xdf](https://0xdf.gitlab.io/2023/08/12/htb-busqueda.html) |
| Easy | **Cap** | 05 Jun 2021 | 已有Lab | pcap, idor, feroxbuster, wireshark, credentials | [0xdf](https://0xdf.gitlab.io/2021/10/02/htb-cap.html) |
| Easy | **Chemistry** | 19 Oct 2024 | 候选库已有记录 | cif, flask, feroxbuster, cve-2024-23346, pymatgen | [0xdf](https://0xdf.gitlab.io/2025/03/08/htb-chemistry.html) |
| Easy | **Code** | 22 Mar 2025 | 候选库已有记录 | ubuntu, python, flask, feroxbuster, filter | [0xdf](https://0xdf.gitlab.io/2025/08/02/htb-code.html) |
| Easy | **CodeTwo** | 16 Aug 2025 | 待逐台审查 | linux, ubuntu, python, flask, gunicorn | [0xdf](https://0xdf.gitlab.io/2026/01/31/htb-codetwo.html) |
| Easy | **Codify** | 04 Nov 2023 | 待逐台审查 | ubuntu, nodejs, express, js-vm2, cve-2023-37903 | [0xdf](https://0xdf.gitlab.io/2024/04/06/htb-codify.html) |
| Easy | **Conversor** | 25 Oct 2025 | 待逐台审查 | burp, burp-repeater, ubuntu, flask, python | [0xdf](https://0xdf.gitlab.io/2026/03/21/htb-conversor.html) |
| Easy | **CozyHosting** | 02 Sep 2023 | 候选库已有记录 | ubuntu, java, spring-boot, spring-boot-actuator, feroxbuster | [0xdf](https://0xdf.gitlab.io/2024/03/02/htb-cozyhosting.html) |
| Easy | **Curling** | 27 Oct 2018 | 待逐台审查 | joomla, searchsploit, webshell, cron, pspy | [0xdf](https://0xdf.gitlab.io/2019/03/30/htb-curling.html) |
| Easy | **Data** | 01 Jul 2025 | 待逐台审查 | vulnlab, grafana, cve-2021-43798, directory-traversal, file-read | [0xdf](https://0xdf.gitlab.io/2025/07/01/htb-data.html) |
| Easy | **Delivery** | 09 Jan 2021 | 候选库已有记录 | vhosts, osticket, mattermost, password-reuse, mysql | [0xdf](https://0xdf.gitlab.io/2021/05/22/htb-delivery.html) |
| Easy | **DevVortex** | 25 Nov 2023 | 已有Lab | ubuntu, ffuf, subdomain, joomla, cve-2023-23752 | [0xdf](https://0xdf.gitlab.io/2024/04/27/htb-devvortex.html) |
| Easy | **Doctor** | 26 Sep 2020 | 候选库已有记录 | splunk, vhosts, flask, payloadsallthethings, ssti | [0xdf](https://0xdf.gitlab.io/2021/02/06/htb-doctor.html) |
| Easy | **Dog** | 08 Mar 2025 | 候选库已有记录 | ubuntu, backdrop-cms, feroxbuster, source-code, backdrop-plugin | [0xdf](https://0xdf.gitlab.io/2025/07/12/htb-dog.html) |
| Easy | **Down** | 14 Jun 2025 | 候选库已有记录 | vulnlab, ubuntu, feroxbuster, ssrf, ffuf | [0xdf](https://0xdf.gitlab.io/2025/06/17/htb-down.html) |
| Easy | **Editor** | 02 Aug 2025 | 候选库已有记录 | ubuntu, xwiki, ffuf, subdomain, react | [0xdf](https://0xdf.gitlab.io/2025/12/06/htb-editor.html) |
| Easy | **Editorial** | 15 Jun 2024 | 已有Lab | ubuntu, python, flask, ssrf, feroxbuster | [0xdf](https://0xdf.gitlab.io/2024/10/19/htb-editorial.html) |
| Easy | **Expressway** | 20 Sep 2025 | 待逐台审查 | udp, ike, ike-scan, ike-aggressive, ipsec | [0xdf](https://0xdf.gitlab.io/2026/03/07/htb-expressway.html) |
| Easy | **Forgotten** | 16 Sep 2025 | 待逐台审查 | vulnlab, ubuntu, debian, docker, feroxbuster | [0xdf](https://0xdf.gitlab.io/2025/09/16/htb-forgotten.html) |
| Easy | **FriendZone** | 09 Feb 2019 | 候选库已有记录 | smbmap, smbclient, gobuster, zone-transfer, dns | [0xdf](https://0xdf.gitlab.io/2019/07/13/htb-friendzone.html) |
| Easy | **Frolic** | 13 Oct 2018 | 待逐台审查 | smbmap, smbclient, node-red, gobuster, php | [0xdf](https://0xdf.gitlab.io/2019/03/23/htb-frolic.html) |
| Easy | **GoodGames** | 21 Feb 2022 | 已有Lab | uni-ctf, vhosts, sqli, sqli-bypass, sqli-union | [0xdf](https://0xdf.gitlab.io/2022/02/23/htb-goodgames.html) |
| Easy | **GreenHorn** | 20 Jul 2024 | 待逐台审查 | ubuntu, pluck-cms, gitea, pluck-module, webshell | [0xdf](https://0xdf.gitlab.io/2024/12/07/htb-greenhorn.html) |
| Easy | **Haystack** | 29 Jun 2019 | 待逐台审查 | gobuster, steganography, elasticsearch, ssh, kibana | [0xdf](https://0xdf.gitlab.io/2019/11/02/htb-haystack.html) |
| Easy | **Headless** | 23 Mar 2024 | 候选库已有记录 | debian, flask, python, burp, burp-repeater | [0xdf](https://0xdf.gitlab.io/2024/07/20/htb-headless.html) |
| Easy | **Help** | 19 Jan 2019 | 待逐台审查 | graphql, curl, crackstation, gobuster, helpdeskz | [0xdf](https://0xdf.gitlab.io/2019/06/08/htb-help.html) |
| Easy | **Horizontall** | 28 Aug 2021 | 候选库已有记录 | feroxbuster, source-code, vhosts, strapi, cve-2019-18818 | [0xdf](https://0xdf.gitlab.io/2022/02/05/htb-horizontall.html) |
| Easy | **Inject** | 11 Mar 2023 | 已有Lab | ubuntu, file-read, directory-traversal, tomcat, feroxbuster | [0xdf](https://0xdf.gitlab.io/2023/07/08/htb-inject.html) |
| Easy | **Irked** | 17 Nov 2018 | 待逐台审查 | searchsploit, exploit-db, hexchat, irc, python | [0xdf](https://0xdf.gitlab.io/2019/04/27/htb-irked.html) |
| Easy | **Keeper** | 12 Aug 2023 | 待逐台审查 | request-tracker, default-creds, keepass, cve-2022-32784, dotnet | [0xdf](https://0xdf.gitlab.io/2024/02/10/htb-keeper.html) |
| Easy | **Knife** | 22 May 2021 | 待逐台审查 | php-backdoor, feroxbuster, php-8.1.0-dev, sudo, knife | [0xdf](https://0xdf.gitlab.io/2021/08/28/htb-knife.html) |
| Easy | **Laboratory** | 14 Nov 2020 | 待逐台审查 | gitlab, vhosts, gobuster, searchsploit, cve-2020-10977 | [0xdf](https://0xdf.gitlab.io/2021/04/17/htb-laboratory.html) |
| Easy | **LaCasaDePapel** | 30 Mar 2019 | 待逐台审查 | vsftpd, searchsploit, python, psy, php | [0xdf](https://0xdf.gitlab.io/2019/07/27/htb-lacasadepapel.html) |
| Easy | **Lame** | 14 Mar 2017 | 候选库已有记录 | ftp, vsftpd, samba, searchsploit, exploit | [0xdf](https://0xdf.gitlab.io/2020/04/07/htb-lame.html) |
| Easy | **Late** | 23 Apr 2022 | 待逐台审查 | ocr, flask, kolourpaint, tesseract, burp-repeater | [0xdf](https://0xdf.gitlab.io/2022/07/30/htb-late.html) |
| Easy | **LinkVortex** | 07 Dec 2024 | 待逐台审查 | subdomain, ffuf, ghost, git, git-dumper | [0xdf](https://0xdf.gitlab.io/2025/04/12/htb-linkvortex.html) |
| Easy | **Manage** | 29 Jul 2025 | 待逐台审查 | vulnlab, ubuntu, tomcat, feroxbuster, java-rmi | [0xdf](https://0xdf.gitlab.io/2025/07/29/htb-manage.html) |
| Easy | **MetaTwo** | 29 Oct 2022 | 待逐台审查 | wfuzz, php, wordpress, bookingpress, cve-2022-0739 | [0xdf](https://0xdf.gitlab.io/2023/04/29/htb-metatwo.html) |
| Easy | **Mirai** | 01 Sep 2017 | 待逐台审查 | raspberrypi, feroxbuster, plex, pihole, default-creds | [0xdf](https://0xdf.gitlab.io/2022/05/18/htb-mirai.html) |
| Easy | **MonitorsTwo** | 29 Apr 2023 | 待逐台审查 | ubuntu, cacti, cve-2022-46169, command-injection, metasploit | [0xdf](https://0xdf.gitlab.io/2023/09/02/htb-monitorstwo.html) |
| Easy | **Networked** | 24 Aug 2019 | 待逐台审查 | apache, dirsearch, php, upload, webshell | [0xdf](https://0xdf.gitlab.io/2019/11/16/htb-networked.html) |
| Easy | **Nibbles** | 13 Jan 2018 | 已有Lab | meterpreter, sudo, cve-2015-6967, oscp-like-v2, oscp-like-v1 | [0xdf](https://0xdf.gitlab.io/2018/06/30/htb-nibbles.html) |
| Easy | **Nocturnal** | 12 Apr 2025 | 待逐台审查 | ubuntu, feroxbuster, idor, command-injection, burp | [0xdf](https://0xdf.gitlab.io/2025/08/16/htb-nocturnal.html) |
| Easy | **NodeBlog** | 10 Jan 2022 | 已有Lab | uhc, youtube, python, feroxbuster, nodejs | [0xdf](https://0xdf.gitlab.io/2022/01/10/htb-nodeblog.html) |
| Easy | **Nunchucks** | 02 Nov 2021 | 待逐台审查 | uhc, wfuzz, vhosts, feroxbuster, ssti | [0xdf](https://0xdf.gitlab.io/2021/11/02/htb-nunchucks.html) |
| Easy | **OpenAdmin** | 04 Jan 2020 | 已有Lab | gobuster, opennetadmin, searchsploit, password-reuse, webshell | [0xdf](https://0xdf.gitlab.io/2020/05/02/htb-openadmin.html) |
| Easy | **OpenSource** | 21 May 2022 | 待逐台审查 | upload, source-code, git, git-hooks, flask | [0xdf](https://0xdf.gitlab.io/2022/10/08/htb-opensource.html) |
| Easy | **Outbound** | 12 Jul 2025 | 待逐台审查 | assume-breach, ubuntu, netexec, roundcube, cve-2025-49113 | [0xdf](https://0xdf.gitlab.io/2025/11/15/htb-outbound.html) |
| Easy | **Pandora** | 08 Jan 2022 | 候选库已有记录 | feroxbuster, vhosts, snmp, snmpwalk, snmpbulkwalk | [0xdf](https://0xdf.gitlab.io/2022/05/21/htb-pandora.html) |
| Easy | **Paper** | 05 Feb 2022 | 候选库已有记录 | feroxbuster, wfuzz, vhosts, wordpress, wpscan | [0xdf](https://0xdf.gitlab.io/2022/06/18/htb-paper.html) |
| Easy | **PC** | 20 May 2023 | 候选库已有记录 | ubuntu, grpc, grpcurl, sqlite, sqli | [0xdf](https://0xdf.gitlab.io/2023/10/07/htb-pc.html) |
| Easy | **Perfection** | 02 Mar 2024 | 待逐台审查 | ubuntu, ruby, ruby-sinatra, ruby-webrick, ssti | [0xdf](https://0xdf.gitlab.io/2024/07/06/htb-perfection.html) |
| Easy | **PermX** | 06 Jul 2024 | 待逐台审查 | ubuntu, ffuf, subdomain, feroxbuster, chamilo | [0xdf](https://0xdf.gitlab.io/2024/11/02/htb-permx.html) |
| Easy | **Photobomb** | 08 Oct 2022 | 已有Lab | bash, bash-test, feroxbuster, image-magick, command-injection | [0xdf](https://0xdf.gitlab.io/2023/02/11/htb-photobomb.html) |
| Easy | **Pilgrimage** | 24 Jun 2023 | 待逐台审查 | debian, git, git-dumper, feroxbuster, cve-2022-44268 | [0xdf](https://0xdf.gitlab.io/2023/11/25/htb-pilgrimage.html) |
| Easy | **Planning** | 10 May 2025 | 待逐台审查 | assume-breach, ffuf, subdomain, grafana, nginx | [0xdf](https://0xdf.gitlab.io/2025/09/13/htb-planning.html) |
| Easy | **Postman** | 02 Nov 2019 | 候选库已有记录 | webmin, redis, ssh, john, credentials | [0xdf](https://0xdf.gitlab.io/2020/03/14/htb-postman.html) |
| Easy | **Precious** | 26 Nov 2022 | 已有Lab | subdomain, ffuf, ruby, phusion, passenger | [0xdf](https://0xdf.gitlab.io/2023/05/20/htb-precious.html) |
| Easy | **Previse** | 07 Aug 2021 | 待逐台审查 | execute-after-redirect, burp, burp-repeater, source-code, php | [0xdf](https://0xdf.gitlab.io/2022/01/08/htb-previse.html) |
| Easy | **RedPanda** | 09 Jul 2022 | 待逐台审查 | spring-boot, ssti, feroxbuster, wfuzz, filter | [0xdf](https://0xdf.gitlab.io/2022/11/26/htb-redpanda.html) |
| Easy | **Reset** | 15 Jul 2025 | 候选库已有记录 | vulnlab, ubuntu, berkeley-r-commands, feroxbuster, burp | [0xdf](https://0xdf.gitlab.io/2025/07/15/htb-reset.html) |
| Easy | **RouterSpace** | 26 Feb 2022 | 待逐台审查 | ubuntu, android, apk, feroxbuster, apktool | [0xdf](https://0xdf.gitlab.io/2022/07/09/htb-routerspace.html) |
| Easy | **Safe** | 27 Jul 2019 | 候选库已有记录 | rop, pwntools, bof, python, exploit | [0xdf](https://0xdf.gitlab.io/2019/10/26/htb-safe.html) |
| Easy | **Sau** | 08 Jul 2023 | 待逐台审查 | request-baskets, feroxbuster, cve-2023-27163, ssrf, maltrail | [0xdf](https://0xdf.gitlab.io/2024/01/06/htb-sau.html) |
| Easy | **ScriptKiddie** | 06 Feb 2021 | 待逐台审查 | searchsploit, msfvenom, cve-2020-7384, msfconsole, command-injection | [0xdf](https://0xdf.gitlab.io/2021/06/05/htb-scriptkiddie.html) |
| Easy | **Sea** | 10 Aug 2024 | 待逐台审查 | feroxbuster, wondercms, cve-2023-41425, xss, plugin | [0xdf](https://0xdf.gitlab.io/2024/12/21/htb-sea.html) |
| Easy | **Secret** | 30 Oct 2021 | 候选库已有记录 | jwt, pyjwt, express, feroxbuster, api | [0xdf](https://0xdf.gitlab.io/2022/03/26/htb-secret.html) |
| Easy | **Shocker** | 30 Sep 2017 | 已有Lab | feroxbuster, cgi, shellshock, bashbug, burp | [0xdf](https://0xdf.gitlab.io/2021/05/25/htb-shocker.html) |
| Easy | **Shoppy** | 17 Sep 2022 | 待逐台审查 | feroxbuster, nosql-injection, mattermost, nosql-auth-bypass, burp | [0xdf](https://0xdf.gitlab.io/2023/01/14/htb-shoppy.html) |
| Easy | **Sightless** | 07 Sep 2024 | 待逐台审查 | ftp, lftp, ftp-tls, feroxbuster, sqlpad | [0xdf](https://0xdf.gitlab.io/2025/01/11/htb-sightless.html) |
| Easy | **Soccer** | 17 Dec 2022 | 已有Lab | ffuf, subdomain, ferobuster, express, ubuntu | [0xdf](https://0xdf.gitlab.io/2023/06/10/htb-soccer.html) |
| Easy | **soulmate** | 06 Sep 2025 | 待逐台审查 | ubuntu, ffuf, subdomain, php, crush-ftp | [0xdf](https://0xdf.gitlab.io/2026/02/14/htb-soulmate.html) |
| Easy | **Squashed** | 10 Nov 2022 | 待逐台审查 | feroxbuster, nfs, showmount, x11, xauthority | [0xdf](https://0xdf.gitlab.io/2022/11/21/htb-squashed.html) |
| Easy | **SteamCloud** | 14 Feb 2022 | 待逐台审查 | uni-ctf, kubernetes, minikube, kubectl, kubeletctl | [0xdf](https://0xdf.gitlab.io/2022/02/14/htb-steamcloud.html) |
| Easy | **Stocker** | 14 Jan 2023 | 待逐台审查 | ubuntu, ffuf, subdomain, feroxbuster, burp | [0xdf](https://0xdf.gitlab.io/2023/06/24/htb-stocker.html) |
| Easy | **SwagShop** | 11 May 2019 | 待逐台审查 | magento, gobuster, deserialization, webshell, sudo | [0xdf](https://0xdf.gitlab.io/2019/09/28/htb-swagshop.html) |
| Easy | **Tabby** | 20 Jun 2020 | 待逐台审查 | lfi, php, gobuster, tomcat, host-manager | [0xdf](https://0xdf.gitlab.io/2020/11/07/htb-tabby.html) |
| Easy | **Teacher** | 01 Dec 2018 | 待逐台审查 | debian, stretch, gobuster, skipfish, hydra | [0xdf](https://0xdf.gitlab.io/2019/04/20/htb-teacher.html) |
| Easy | **Titanic** | 15 Feb 2025 | 待逐台审查 | ubuntu, ffuf, subdomain, flask, feroxbuster | [0xdf](https://0xdf.gitlab.io/2025/06/21/htb-titanic.html) |
| Easy | **Topology** | 10 Jun 2023 | 待逐台审查 | ubuntu, feroxbuster, ffuf, subdomain, latex | [0xdf](https://0xdf.gitlab.io/2023/11/04/htb-topology.html) |
| Easy | **Traceback** | 14 Mar 2020 | 待逐台审查 | webshell, vim, gobuster, smevk, lua | [0xdf](https://0xdf.gitlab.io/2020/08/15/htb-traceback.html) |
| Easy | **Traverxec** | 16 Nov 2019 | 待逐台审查 | nostromo, searchsploit, metasploit, htpasswd, hashcat | [0xdf](https://0xdf.gitlab.io/2020/04/11/htb-traverxec.html) |
| Easy | **Trick** | 18 Jun 2022 | 已有Lab | smtp, smtp-user-enum, zone-transfer, vhosts, wfuzz | [0xdf](https://0xdf.gitlab.io/2022/10/29/htb-trick.html) |
| Easy | **TwoMillion** | 07 Jun 2023 | 候选库已有记录 | ffuf, feroxbuster, php, ubuntu, javascript | [0xdf](https://0xdf.gitlab.io/2023/06/07/htb-twomillion.html) |
| Easy | **UnderPass** | 21 Dec 2024 | 候选库已有记录 | snmp, snmpwalk, daloradius, feroxbuster, default-creds | [0xdf](https://0xdf.gitlab.io/2025/05/10/htb-underpass.html) |
| Easy | **Usage** | 13 Apr 2024 | 已有Lab | ubuntu, ffuf, subdomain, laravel, sqli | [0xdf](https://0xdf.gitlab.io/2024/08/10/htb-usage.html) |
| Easy | **Valentine** | 17 Feb 2018 | 候选库已有记录 | heartbleed, tmux, dirtycow, oscp-like-v2, oscp-like-v1 | [0xdf](https://0xdf.gitlab.io/2018/07/28/htb-valentine.html) |
| Easy | **Validation** | 13 Sep 2021 | 已有Lab | uhc, cookies, feroxbuster, burp, burp-repeater | [0xdf](https://0xdf.gitlab.io/2021/09/14/htb-validation.html) |
| Easy | **Wifinetic** | 13 Sep 2023 | 待逐台审查 | openwrt, wpa, reaver, wps, wps-bruteforce | [0xdf](https://0xdf.gitlab.io/2023/09/16/htb-wifinetic.html) |
| Easy | **Writeup** | 08 Jun 2019 | 候选库已有记录 | robots-txt, cmsms, sqli, credentials, injection | [0xdf](https://0xdf.gitlab.io/2019/10/12/htb-writeup.html) |
| Medium | **Agile** | 04 Mar 2023 | 待逐台审查 | ubuntu, flask, python, feroxbuster, file-read | [0xdf](https://0xdf.gitlab.io/2023/08/05/htb-agile.html) |
| Medium | **AI** | 09 Nov 2019 | 候选库已有记录 | gobuster, text2speech, flite, sqli, tomcat | [0xdf](https://0xdf.gitlab.io/2020/01/25/htb-ai.html) |
| Medium | **Ambassador** | 01 Oct 2022 | 待逐台审查 | feroxbuster, grafana, searchsploit, cve-2021-43798, file-read | [0xdf](https://0xdf.gitlab.io/2023/01/28/htb-ambassador.html) |
| Medium | **Apocalyst** | 18 Aug 2017 | 待逐台审查 | wordpress, wpscan, gobuster, wfuzz, steghide | [0xdf](https://0xdf.gitlab.io/2021/02/09/htb-apocalyst.html) |
| Medium | **Aragog** | 10 Feb 2018 | 候选库已有记录 | xxe, ssh, pspy, wordpress, cron | [0xdf](https://0xdf.gitlab.io/2018/07/21/htb-aragog.html) |
| Medium | **Awkward** | 22 Oct 2022 | 待逐台审查 | webpack, vuejs, wfuzz, auth-bypass, jwt | [0xdf](https://0xdf.gitlab.io/2023/02/25/htb-awkward.html) |
| Medium | **Backend** | 12 Apr 2022 | 待逐台审查 | api, json, uvicorn, feroxbuster, wfuzz | [0xdf](https://0xdf.gitlab.io/2022/04/12/htb-backend.html) |
| Medium | **BackendTwo** | 02 May 2022 | 待逐台审查 | uhc, uvicorn, python, api, json | [0xdf](https://0xdf.gitlab.io/2022/05/02/htb-backendtwo.html) |
| Medium | **Backfire** | 18 Jan 2025 | 待逐台审查 | debian, havoc, cve-2024-41570, ssrf, ssrf-websocket | [0xdf](https://0xdf.gitlab.io/2025/06/07/htb-backfire.html) |
| Medium | **Bagel** | 18 Feb 2023 | 待逐台审查 | python, flask, source-code, file-read, dotnet | [0xdf](https://0xdf.gitlab.io/2023/06/03/htb-bagel.html) |
| Medium | **Bamboo** | 07 Oct 2025 | 待逐台审查 | vulnlab, ubuntu, squid, proxychains, foxyproxy | [0xdf](https://0xdf.gitlab.io/2026/02/03/htb-bamboo.html) |
| Medium | **Barrier** | 12 Feb 2026 | 候选库已有记录 | vulnlab, ubuntu, lft, container, gitlab | [0xdf](https://0xdf.gitlab.io/2026/03/03/htb-barrier.html) |
| Medium | **Bitlab** | 07 Sep 2019 | 待逐台审查 | bookmark, javascript, obfuscation, webshell, git | [0xdf](https://0xdf.gitlab.io/2020/01/11/htb-bitlab.html) |
| Medium | **Blurry** | 08 Jun 2024 | 待逐台审查 | debian, ffuf, subdomain, rocket-chat, feroxbuster | [0xdf](https://0xdf.gitlab.io/2024/10/12/htb-blurry.html) |
| Medium | **Bolt** | 25 Sep 2021 | 待逐台审查 | youtube, vhosts, wfuzz, ffuf, docker | [0xdf](https://0xdf.gitlab.io/2022/02/19/htb-bolt.html) |
| Medium | **Book** | 22 Feb 2020 | 待逐台审查 | ubuntu, gobuster, sql-truncation, sql, xss | [0xdf](https://0xdf.gitlab.io/2020/07/11/htb-book.html) |
| Medium | **BroScience** | 07 Jan 2023 | 候选库已有记录 | php, feroxbuster, file-read, directory-traversal, filter | [0xdf](https://0xdf.gitlab.io/2023/04/08/htb-broscience.html) |
| Medium | **Browsed** | 10 Jan 2026 | 候选库已有记录 | ubuntu, chrome-extension, feroxbuster, gitea, python | [0xdf](https://0xdf.gitlab.io/2026/03/28/htb-browsed.html) |
| Medium | **Bucket** | 17 Oct 2020 | 待逐台审查 | s3, aws, awscli, vhosts, wfuzz | [0xdf](https://0xdf.gitlab.io/2021/04/24/htb-bucket.html) |
| Medium | **Build** | 05 Aug 2025 | 待逐台审查 | vulnlab, ubuntu, lft, gitea, rsync | [0xdf](https://0xdf.gitlab.io/2025/08/05/htb-build.html) |
| Medium | **Builder** | 12 Feb 2024 | 待逐台审查 | cve-2024-23897, file-read, jenkins, jenkins-cli, youtube | [0xdf](https://0xdf.gitlab.io/2024/02/12/htb-builder.html) |
| Medium | **Cache** | 09 May 2020 | 待逐台审查 | ubuntu, gobuster, vhosts, javascript, credentials | [0xdf](https://0xdf.gitlab.io/2020/10/10/htb-cache.html) |
| Medium | **Canape** | 14 Apr 2018 | 待逐台审查 | python, python-pickle, deserialization, couchdb, flask | [0xdf](https://0xdf.gitlab.io/2018/09/15/htb-canape.html) |
| Medium | **Carrier** | 22 Sep 2018 | 待逐台审查 | injection, command-injection, bgp-hijack, gobuster, snmp | [0xdf](https://0xdf.gitlab.io/2019/03/16/htb-carrier.html) |
| Medium | **Cat** | 01 Feb 2025 | 候选库已有记录 | ubuntu, feroxbuster, php, source-code, git | [0xdf](https://0xdf.gitlab.io/2025/07/05/htb-cat.html) |
| Medium | **Catch** | 12 Mar 2022 | 待逐台审查 | apk, android, feroxbuster, gitea, swagger | [0xdf](https://0xdf.gitlab.io/2022/07/23/htb-catch.html) |
| Medium | **Celestial** | 10 Mar 2018 | 待逐台审查 | nodejs, deserialization, pspy, cron, oswe-like | [0xdf](https://0xdf.gitlab.io/2018/08/25/htb-celestial.html) |
| Medium | **Chaos** | 15 Dec 2018 | 待逐台审查 | webmin, gobuster, wordpress, wpscan, imap | [0xdf](https://0xdf.gitlab.io/2019/05/25/htb-chaos.html) |
| Medium | **Clicker** | 23 Sep 2023 | 待逐台审查 | ubuntu, ffuf, php, feroxbuster, nfs | [0xdf](https://0xdf.gitlab.io/2024/01/27/htb-clicker.html) |
| Medium | **Craft** | 13 Jul 2019 | 候选库已有记录 | gogs, api, wfuzz, flask, python | [0xdf](https://0xdf.gitlab.io/2020/01/04/htb-craft.html) |
| Medium | **Cronos** | 22 Mar 2017 | 候选库已有记录 | dns, nslookup, zone-transfer, dig, gobuster | [0xdf](https://0xdf.gitlab.io/2020/04/14/htb-cronos.html) |
| Medium | **Cypher** | 01 Mar 2025 | 候选库已有记录 | ubuntu, wappalyzer, feroxbuster, java, java-jar | [0xdf](https://0xdf.gitlab.io/2025/07/26/htb-cypher.html) |
| Medium | **DevOops** | 02 Jun 2018 | 待逐台审查 | xxe, ssh, git, python-pickle, deserialization | [0xdf](https://0xdf.gitlab.io/2018/10/13/htb-devoops.html) |
| Medium | **Devzat** | 16 Oct 2021 | 待逐台审查 | ubuntu, vhosts, wfuzz, devzat, feroxbuster | [0xdf](https://0xdf.gitlab.io/2022/03/12/htb-devzat.html) |
| Medium | **Dynstr** | 12 Jun 2021 | 待逐台审查 | dynamic-dns, no-ip, feroxbuster, dnsenum, command-injection | [0xdf](https://0xdf.gitlab.io/2021/10/16/htb-dynstr.html) |
| Medium | **Encoding** | 28 Jan 2023 | 待逐台审查 | php, file-read, lfi, feroxbuster, wfuzz | [0xdf](https://0xdf.gitlab.io/2023/04/15/htb-encoding.html) |
| Medium | **Enterprise** | 28 Oct 2017 | 待逐台审查 | docker, ubuntu, debian, wordpress, joomla | [0xdf](https://0xdf.gitlab.io/2021/06/16/htb-enterprise.html) |
| Medium | **Environment** | 03 May 2025 | 已有Lab | debian, nginx, laravel, php, feroxbuster | [0xdf](https://0xdf.gitlab.io/2025/09/06/htb-environment.html) |
| Medium | **Epsilon** | 07 Feb 2022 | 待逐台审查 | feroxbuster, git, git-dumper, source-code, flask | [0xdf](https://0xdf.gitlab.io/2022/03/10/htb-epsilon.html) |
| Medium | **Era** | 26 Jul 2025 | 候选库已有记录 | ubuntu, ffuf, subdomain, feroxbuster, idor | [0xdf](https://0xdf.gitlab.io/2025/11/29/htb-era.html) |
| Medium | **Europa** | 23 Jun 2017 | 待逐台审查 | vhosts, wfuzz, sqli, injection, sqlmap | [0xdf](https://0xdf.gitlab.io/2021/02/02/htb-europa.html) |
| Medium | **EvilCUPS** | 02 Oct 2024 | 待逐台审查 | debian, cups, cve-2024-47176, cve-2024-47076, cve-2024-47175 | [0xdf](https://0xdf.gitlab.io/2024/10/02/htb-evilcups.html) |
| Medium | **Faculty** | 02 Jul 2022 | 待逐台审查 | php, feroxbuster, sqli, sqli-bypass, auth-bypass | [0xdf](https://0xdf.gitlab.io/2022/10/22/htb-faculty.html) |
| Medium | **Flustered** | 31 Jan 2022 | 待逐台审查 | uni-ctf, feroxbuster, wfuzz, vhosts, squid | [0xdf](https://0xdf.gitlab.io/2022/02/09/htb-flustered.html) |
| Medium | **FluxCapacitor** | 16 Dec 2017 | 待逐台审查 | waf, wfuzz, sudo | [0xdf](https://0xdf.gitlab.io/2018/05/12/htb-fluxcapacitor.html) |
| Medium | **Forge** | 11 Sep 2021 | 已有Lab | wfuzz, ssrf, feroxbuster, vhosts, filter | [0xdf](https://0xdf.gitlab.io/2022/01/22/htb-forge.html) |
| Medium | **Forgot** | 12 Nov 2022 | 待逐台审查 | flask, burp, burp-proxy, varnish, cache | [0xdf](https://0xdf.gitlab.io/2023/03/04/htb-forgot.html) |
| Medium | **Format** | 13 May 2023 | 待逐台审查 | ffuf, subdomain, debian, feroxbuster, gitea | [0xdf](https://0xdf.gitlab.io/2023/09/30/htb-format.html) |
| Medium | **Gavel** | 29 Nov 2025 | 候选库已有记录 | ubuntu, php, git-dumper, source-code, idor | [0xdf](https://0xdf.gitlab.io/2026/03/14/htb-gavel.html) |
| Medium | **Giveback** | 01 Nov 2025 | 候选库已有记录 | ubuntu, debian, container, kubernetes, wordpress | [0xdf](https://0xdf.gitlab.io/2026/02/21/htb-giveback.html) |
| Medium | **Gobox** | 30 Aug 2021 | 待逐台审查 | uhc, ubuntu, golang, ssti, feroxbuster | [0xdf](https://0xdf.gitlab.io/2021/08/30/htb-gobox.html) |
| Medium | **HackNet** | 13 Sep 2025 | 待逐台审查 | debian, django, django-pickle, feroxbuster, ffuf | [0xdf](https://0xdf.gitlab.io/2026/01/17/htb-hacknet.html) |
| Medium | **Haircut** | 26 May 2017 | 待逐台审查 | php, upload, command-injection, parameter-injection, webshell | [0xdf](https://0xdf.gitlab.io/2020/09/10/htb-haircut.html) |
| Medium | **Hawk** | 14 Jul 2018 | 待逐台审查 | drupal, ftp, openssl, openssl-bruteforce, php | [0xdf](https://0xdf.gitlab.io/2018/11/30/htb-hawk.html) |
| Medium | **Heal** | 14 Dec 2024 | 待逐台审查 | ubuntu, ffuf, subdomain, wkhtmltopdf, exiftool | [0xdf](https://0xdf.gitlab.io/2025/05/17/htb-heal.html) |
| Medium | **Health** | 20 Aug 2022 | 候选库已有记录 | feroxbuster, laravel, redirect, hook, gogs | [0xdf](https://0xdf.gitlab.io/2023/01/07/htb-health.html) |
| Medium | **IClean** | 06 Apr 2024 | 待逐台审查 | ubuntu, flask, feroxbuster, burp, burp-repeater | [0xdf](https://0xdf.gitlab.io/2024/08/03/htb-iclean.html) |
| Medium | **Imagery** | 27 Sep 2025 | 候选库已有记录 | xss, flask, python, werkzeug, command-injection | [0xdf](https://0xdf.gitlab.io/2026/01/24/htb-imagery.html) |
| Medium | **Inception** | 02 Dec 2017 | 待逐台审查 | dompdf, feroxbuster, squid, proxychains, wfuzz | [0xdf](https://0xdf.gitlab.io/2022/04/04/htb-inception.html) |
| Medium | **Instant** | 12 Oct 2024 | 候选库已有记录 | apk, android, feroxbuster, appetize, android-emulation | [0xdf](https://0xdf.gitlab.io/2025/03/01/htb-instant.html) |
| Medium | **Interface** | 11 Feb 2023 | 待逐台审查 | ubuntu, next-js, feroxbuster, subdomain, api | [0xdf](https://0xdf.gitlab.io/2023/05/13/htb-interface.html) |
| Medium | **Investigation** | 21 Jan 2023 | 待逐台审查 | php, exiftool, feroxbuster, cve-2022-23935, command-injection | [0xdf](https://0xdf.gitlab.io/2023/04/22/htb-investigation.html) |
| Medium | **Jarmis** | 27 Sep 2021 | 待逐台审查 | ja3, ja3s, jarm, tls, vhosts | [0xdf](https://0xdf.gitlab.io/2021/09/27/htb-jarmis.html) |
| Medium | **Jarvis** | 22 Jun 2019 | 待逐台审查 | waf, gobuster, sqli, injection, sqlmap | [0xdf](https://0xdf.gitlab.io/2019/11/09/htb-jarvis.html) |
| Medium | **Jewel** | 10 Oct 2020 | 待逐台审查 | gitweb, git, ruby, rails, gemfile | [0xdf](https://0xdf.gitlab.io/2021/02/13/htb-jewel.html) |
| Medium | **Jupiter** | 03 Jun 2023 | 待逐台审查 | ffuf, feroxbuster, grafana, postgresql, cve-2019-9193 | [0xdf](https://0xdf.gitlab.io/2023/10/21/htb-jupiter.html) |
| Medium | **Lazy** | 03 May 2017 | 待逐台审查 | ubuntu, php, gobuster, cookies, python | [0xdf](https://0xdf.gitlab.io/2020/07/29/htb-lazy.html) |
| Medium | **Lightweight** | 08 Dec 2018 | 待逐台审查 | php, linux, centos, ssh, fail2ban | [0xdf](https://0xdf.gitlab.io/2019/05/11/htb-lightweight.html) |
| Medium | **LogForge** | 23 Dec 2021 | 待逐台审查 | uhc, jsp, jsessionid, tomcat, feroxbuster | [0xdf](https://0xdf.gitlab.io/2021/12/29/htb-logforge.html) |
| Medium | **Magic** | 18 Apr 2020 | 候选库已有记录 | sqli, injection, upload, filter, gobuster | [0xdf](https://0xdf.gitlab.io/2020/08/22/htb-magic.html) |
| Medium | **Mango** | 26 Oct 2019 | 待逐台审查 | certificate, vhosts, wfuzz, nosql, mongo | [0xdf](https://0xdf.gitlab.io/2020/04/18/htb-mango.html) |
| Medium | **Mentor** | 10 Dec 2022 | 待逐台审查 | youtube, snmp, fastapi, flask, feroxbuster | [0xdf](https://0xdf.gitlab.io/2023/03/11/htb-mentor.html) |
| Medium | **Meta** | 22 Jan 2022 | 待逐台审查 | wfuzz, vhosts, feroxbuster, exiftool, composer | [0xdf](https://0xdf.gitlab.io/2022/06/11/htb-meta.html) |
| Medium | **Monitored** | 13 Jan 2024 | 待逐台审查 | nagios, nagiosxi, ldapsearch, snmpwalk, nagios-api | [0xdf](https://0xdf.gitlab.io/2024/05/11/htb-monitored.html) |
| Medium | **MonitorsThree** | 24 Aug 2024 | 候选库已有记录 | ffuf, subdomain, feroxbuster, cacti, sqli | [0xdf](https://0xdf.gitlab.io/2025/01/18/htb-monitorsthree.html) |
| Medium | **Nineveh** | 04 Aug 2017 | 候选库已有记录 | vhosts, gobuster, phpinfo, bruteforce, phpliteadmin | [0xdf](https://0xdf.gitlab.io/2020/04/22/htb-nineveh.html) |
| Medium | **Node** | 14 Oct 2017 | 候选库已有记录 | express, nodejs, feroxbuster, crackstation, john | [0xdf](https://0xdf.gitlab.io/2021/06/08/htb-node.html) |
| Medium | **Noter** | 07 May 2022 | 待逐台审查 | ftp, python, flask, flask-cookie, flask-unsign | [0xdf](https://0xdf.gitlab.io/2022/09/03/htb-noter.html) |
| Medium | **Obscurity** | 30 Nov 2019 | 待逐台审查 | python, gobuster, dirsearch, wfuzz, python-injection | [0xdf](https://0xdf.gitlab.io/2020/05/09/htb-obscurity.html) |
| Medium | **October** | 20 Apr 2017 | 待逐台审查 | webshell, ubuntu, linux, bof, exploit | [0xdf](https://0xdf.gitlab.io/2019/03/26/htb-october.html) |
| Medium | **Olympus** | 21 Apr 2018 | 待逐台审查 | zone-transfer, xdebug, aircrack-ng, 802-11, ssh | [0xdf](https://0xdf.gitlab.io/2018/09/22/htb-olympus.html) |
| Medium | **OnlyForYou** | 22 Apr 2023 | 待逐台审查 | ffuf, subdomain, flask, ubuntu, source-code | [0xdf](https://0xdf.gitlab.io/2023/08/26/htb-onlyforyou.html) |
| Medium | **Ophiuchi** | 13 Feb 2021 | 待逐台审查 | ubuntu, yaml, tomcat, java, java-jar | [0xdf](https://0xdf.gitlab.io/2021/07/03/htb-ophiuchi.html) |
| Medium | **Passage** | 05 Sep 2020 | 待逐台审查 | cutenews, webshell, upload, searchsploit, github | [0xdf](https://0xdf.gitlab.io/2021/03/06/htb-passage.html) |
| Medium | **Pit** | 15 May 2021 | 候选库已有记录 | centos, udp, snmp, feroxbuster, snmpwalk | [0xdf](https://0xdf.gitlab.io/2021/09/25/htb-pit.html) |
| Medium | **Popcorn** | 15 Mar 2017 | 待逐台审查 | ubuntu, karmic, gobuster, torrent-hoster, filter | [0xdf](https://0xdf.gitlab.io/2020/06/23/htb-popcorn.html) |
| Medium | **Previous** | 23 Aug 2025 | 候选库已有记录 | ubuntu, nginx, feroxbuster, next-js, wappalyzer | [0xdf](https://0xdf.gitlab.io/2026/01/10/htb-previous.html) |
| Medium | **Principal** | 12 Mar 2026 | 候选库已有记录 | ubuntu, spring-boot, pac4j, java, javascript | [0xdf](https://0xdf.gitlab.io/2026/03/30/htb-principal.html) |
| Medium | **Ransom** | 15 Mar 2022 | 待逐台审查 | uhc, type-juggling, ubuntu, php, laravel | [0xdf](https://0xdf.gitlab.io/2022/03/15/htb-ransom.html) |
| Medium | **Ready** | 12 Dec 2020 | 候选库已有记录 | ubuntu, gitlab, cve-2018-19571, ssrf, cve-2018-19585 | [0xdf](https://0xdf.gitlab.io/2021/05/15/htb-ready.html) |
| Medium | **RedCross** | 10 Nov 2018 | 待逐台审查 | ssh, wfuzz, linux, debian, php | [0xdf](https://0xdf.gitlab.io/2019/04/13/htb-redcross.html) |
| Medium | **Retired** | 02 Apr 2022 | 待逐台审查 | feroxbuster, upload, directory-traversal, file-read, filter | [0xdf](https://0xdf.gitlab.io/2022/08/13/htb-retired.html) |
| Medium | **Runner** | 20 Apr 2024 | 待逐台审查 | ffuf, subdomain, teamcity, ubuntu, feroxbuster | [0xdf](https://0xdf.gitlab.io/2024/08/24/htb-runner.html) |
| Medium | **Sandworm** | 17 Jun 2023 | 待逐台审查 | ubuntu, gpg, pgp, feroxbuster, python | [0xdf](https://0xdf.gitlab.io/2023/11/18/htb-sandworm.html) |
| Medium | **Seal** | 10 Jul 2021 | 待逐台审查 | wfuzz, vhosts, nginx, tomcat, feroxbuster | [0xdf](https://0xdf.gitlab.io/2021/11/13/htb-seal.html) |
| Medium | **Shared** | 23 Jul 2022 | 候选库已有记录 | wfuzz, sqli, sqli-union, sqlmap, burp | [0xdf](https://0xdf.gitlab.io/2022/11/12/htb-shared.html) |
| Medium | **Shibboleth** | 13 Nov 2021 | 待逐台审查 | vhosts, wfuzz, feroxbuster, zabbix, ipmi | [0xdf](https://0xdf.gitlab.io/2022/04/02/htb-shibboleth.html) |
| Medium | **Slonik** | 14 Oct 2025 | 候选库已有记录 | vulnlab, nfs, showmount, netexec, netexec-nfs | [0xdf](https://0xdf.gitlab.io/2026/02/12/htb-slonik.html) |
| Medium | **Sneaky** | 14 May 2017 | 待逐台审查 | udp, snmp, mibs, gobuster, sqli | [0xdf](https://0xdf.gitlab.io/2021/03/02/htb-sneaky.html) |
| Medium | **SneakyMailer** | 11 Jul 2020 | 待逐台审查 | wfuzz, vhosts, gobuster, phishing, swaks | [0xdf](https://0xdf.gitlab.io/2020/11/28/htb-sneakymailer.html) |
| Medium | **Socket** | 25 Mar 2023 | 候选库已有记录 | ffuf, qrcode, python, ubuntu, flask | [0xdf](https://0xdf.gitlab.io/2023/07/15/htb-socket.html) |
| Medium | **SolidState** | 08 Sep 2017 | 待逐台审查 | james, pop3, smtp, bash-completion, ssh | [0xdf](https://0xdf.gitlab.io/2020/04/30/htb-solidstate.html) |
| Medium | **Stratosphere** | 03 Mar 2018 | 待逐台审查 | python, struts, cve-2017-9805, cve-2017-5638, mkfifo-shell | [0xdf](https://0xdf.gitlab.io/2018/09/01/htb-stratosphere.html) |
| Medium | **Strutted** | 23 Jan 2025 | 待逐台审查 | upload, java, struts, docker, dockerfile | [0xdf](https://0xdf.gitlab.io/2025/01/28/htb-strutted.html) |
| Medium | **Surveillance** | 09 Dec 2023 | 待逐台审查 | ubuntu, feroxbuster, craftcms, cve-2023-41892, arbitrary-object-instantiation | [0xdf](https://0xdf.gitlab.io/2024/04/20/htb-surveillance.html) |
| Medium | **TartarSauce** | 12 May 2018 | 待逐台审查 | wordpress, wpscan, php, webshell, rfi | [0xdf](https://0xdf.gitlab.io/2018/10/20/htb-tartarsauce.html) |
| Medium | **Tenet** | 16 Jan 2021 | 待逐台审查 | gobuster, vhosts, wordpress, wpscan, php | [0xdf](https://0xdf.gitlab.io/2021/06/12/htb-tenet.html) |
| Medium | **Tenten** | 22 Mar 2017 | 待逐台审查 | wordpress, wpscan, gobuster, wp-job-manager, cve-2015-6668 | [0xdf](https://0xdf.gitlab.io/2020/07/14/htb-tenten.html) |
| Medium | **TheNotebook** | 06 Mar 2021 | 待逐台审查 | feroxbuster, jwt, jwt-io, upload, webshell | [0xdf](https://0xdf.gitlab.io/2021/07/31/htb-thenotebook.html) |
| Medium | **Time** | 24 Oct 2020 | 待逐台审查 | cve-2019-12384, java, deserialization, json-deserialization, sql | [0xdf](https://0xdf.gitlab.io/2021/04/03/htb-time.html) |
| Medium | **Timing** | 11 Dec 2021 | 待逐台审查 | php, feroxbuster, wfuzz, lfi, directory-traversal | [0xdf](https://0xdf.gitlab.io/2022/06/04/htb-timing.html) |
| Medium | **Trickster** | 21 Sep 2024 | 待逐台审查 | subdomain, ffuf, modsecurity, burp, burp-repeater | [0xdf](https://0xdf.gitlab.io/2025/02/01/htb-trickster.html) |
| Medium | **Unattended** | 13 Apr 2019 | 待逐台审查 | gobuster, sqli, sqlmap, nginx, nginx-aliases | [0xdf](https://0xdf.gitlab.io/2019/08/24/htb-unattended.html) |
| Medium | **Undetected** | 19 Feb 2022 | 候选库已有记录 | feroxbuster, php, wfuzz, vhosts, composer | [0xdf](https://0xdf.gitlab.io/2022/07/02/htb-undetected.html) |
| Medium | **Unicode** | 27 Nov 2021 | 待逐台审查 | flask, python, jwt-io, feroxbuster, jwt-rsa | [0xdf](https://0xdf.gitlab.io/2022/05/07/htb-unicode.html) |
| Medium | **Union** | 22 Nov 2021 | 已有Lab | uhc, sqli, filter, waf, feroxbuster | [0xdf](https://0xdf.gitlab.io/2021/11/22/htb-union.html) |
| Medium | **Unrested** | 05 Dec 2024 | 待逐台审查 | assume-breach, zabbix, burp, burp-repeater, cve-2024-42327 | [0xdf](https://0xdf.gitlab.io/2025/03/04/htb-unrested.html) |
| Medium | **UpDown** | 03 Sep 2022 | 待逐台审查 | ssrf, feroxbuster, wfuzz, subdomain, git | [0xdf](https://0xdf.gitlab.io/2023/01/21/htb-updown.html) |
| Medium | **Vault** | 03 Nov 2018 | 候选库已有记录 | gobuster, php, upload, webshell, ssh | [0xdf](https://0xdf.gitlab.io/2019/04/06/htb-vault.html) |
| Medium | **Waldo** | 04 Aug 2018 | 待逐台审查 | docker, php, ssh, rbash, capabilities | [0xdf](https://0xdf.gitlab.io/2018/12/15/htb-waldo.html) |
| Medium | **Wall** | 14 Sep 2019 | 待逐台审查 | gobuster, hydra, centreon, cve-2019-13024, waf | [0xdf](https://0xdf.gitlab.io/2019/12/07/htb-wall.html) |
| Medium | **Watcher** | 02 Oct 2025 | 待逐台审查 | vulnlab, subdomain, ffuf, ubuntu, zabbix | [0xdf](https://0xdf.gitlab.io/2025/10/09/htb-watcher.html) |
| Medium | **WifineticTwo** | 16 Mar 2024 | 待逐台审查 | ubuntu, openplc, c, flask, flask-unsign | [0xdf](https://0xdf.gitlab.io/2024/07/27/htb-wifinetictwo.html) |
| Medium | **Writer** | 31 Jul 2021 | 候选库已有记录 | feroxbuster, sqli, injection, auth-bypass, ffuf | [0xdf](https://0xdf.gitlab.io/2021/12/11/htb-writer.html) |
| Medium | **Zipping** | 26 Aug 2023 | 已有Lab | ubuntu, php, feroxbuster, zip, file-read | [0xdf](https://0xdf.gitlab.io/2024/01/13/htb-zipping.html) |
| Hard | **AdmirerToo** | 15 Jan 2022 | 待逐台审查 | feroxbuster, vhosts, wfuzz, adminer, cve-2021-21311 | [0xdf](https://0xdf.gitlab.io/2022/05/28/htb-admirertoo.html) |
| Hard | **Altered** | 30 Mar 2022 | 候选库已有记录 | uhc, laravel, php, type-juggling, password-reset | [0xdf](https://0xdf.gitlab.io/2022/03/30/htb-altered.html) |
| Hard | **BigBang** | 25 Jan 2025 | 待逐台审查 | subdomain, wordpress, wordpress-buddyforms, wpscan, cve-2023-26326 | [0xdf](https://0xdf.gitlab.io/2025/05/03/htb-bigbang.html) |
| Hard | **BlockBlock** | 16 Nov 2024 | 待逐台审查 | arch, blockchain, solidity, smart-contract, flask | [0xdf](https://0xdf.gitlab.io/2025/03/29/htb-blockblock.html) |
| Hard | **Calamity** | 30 Jun 2017 | 待逐台审查 | gobuster, webshell, scripting, filter, phpbash | [0xdf](https://0xdf.gitlab.io/2020/08/27/htb-calamity.html) |
| Hard | **Caption** | 14 Sep 2024 | 候选库已有记录 | python, flask, varnish, cache, feroxbuster | [0xdf](https://0xdf.gitlab.io/2025/01/25/htb-caption.html) |
| Hard | **CarpeDiem** | 25 Jun 2022 | 候选库已有记录 | feroxbuster, wfuzz, vhosts, php, trudesk | [0xdf](https://0xdf.gitlab.io/2022/12/03/htb-carpediem.html) |
| Hard | **Chainsaw** | 15 Jun 2019 | 候选库已有记录 | ftp, solidity, smart-contract, blockchain, python | [0xdf](https://0xdf.gitlab.io/2019/11/23/htb-chainsaw.html) |
| Hard | **Charon** | 07 Jul 2017 | 待逐台审查 | gobuster, sqli, injection, command-injection, filter | [0xdf](https://0xdf.gitlab.io/2021/02/16/htb-charon.html) |
| Hard | **Checker** | 22 Feb 2025 | 待逐台审查 | ubuntu, bookstack, laravel, teampass, cve-2023-1545 | [0xdf](https://0xdf.gitlab.io/2025/05/31/htb-checker.html) |
| Hard | **Compromised** | 12 Sep 2020 | 待逐台审查 | ubuntu, litecart, searchsploit, gobuster, mysql | [0xdf](https://0xdf.gitlab.io/2021/01/23/htb-compromised.html) |
| Hard | **CrimeStoppers** | 06 Jan 2018 | 待逐台审查 | php, php-wrapper, lfi, ida, reverse-engineering | [0xdf](https://0xdf.gitlab.io/2018/06/03/htb-crimestoppers.html) |
| Hard | **CyberMonday** | 19 Aug 2023 | 待逐台审查 | debian, php, laravel, feroxbuster, off-by-slash | [0xdf](https://0xdf.gitlab.io/2023/12/02/htb-cybermonday.html) |
| Hard | **Dab** | 14 Jul 2018 | 待逐台审查 | flask, python, nginx, wsgi, memcached | [0xdf](https://0xdf.gitlab.io/2019/02/02/htb-dab.html) |
| Hard | **Developer** | 21 Aug 2021 | 待逐台审查 | youtube, feroxbuster, django, python, crypto | [0xdf](https://0xdf.gitlab.io/2022/01/15/htb-developer.html) |
| Hard | **Download** | 05 Aug 2023 | 候选库已有记录 | ubuntu, express, cookies, crypto, hamc | [0xdf](https://0xdf.gitlab.io/2023/11/11/htb-download.html) |
| Hard | **Drive** | 14 Oct 2023 | 待逐台审查 | ubuntu, django, idor, feroxbuster, ffuf | [0xdf](https://0xdf.gitlab.io/2024/02/17/htb-drive.html) |
| Hard | **Dump** | 30 Oct 2025 | 待逐台审查 | vulnlab, debian, feroxbuster, wildcard-injection, injection | [0xdf](https://0xdf.gitlab.io/2025/11/04/htb-dump.html) |
| Hard | **EarlyAccess** | 04 Sep 2021 | 待逐台审查 | wfuzz, vhosts, php, laravel, xss | [0xdf](https://0xdf.gitlab.io/2022/02/12/htb-earlyaccess.html) |
| Hard | **Ellingson** | 18 May 2019 | 候选库已有记录 | werkzeug, python, flask, debugger, ssh | [0xdf](https://0xdf.gitlab.io/2019/10/19/htb-ellingson.html) |
| Hard | **Eureka** | 26 Apr 2025 | 待逐台审查 | ubuntu, java, spring-boot, feroxbuster, spring-boot-heapdump | [0xdf](https://0xdf.gitlab.io/2025/08/30/htb-eureka.html) |
| Hard | **Extension** | 16 Jul 2022 | 候选库已有记录 | subdomain, password-reset, laravel, feroxbuster, roundcube | [0xdf](https://0xdf.gitlab.io/2023/03/18/htb-extension.html) |
| Hard | **Falafel** | 03 Feb 2018 | 候选库已有记录 | wfuzz, sqlmap, sqli, type-juggling, php | [0xdf](https://0xdf.gitlab.io/2018/06/23/htb-falafel.html) |
| Hard | **Feline** | 29 Aug 2020 | 待逐台审查 | ubuntu, upload, tomcat, deserialization, java | [0xdf](https://0xdf.gitlab.io/2021/02/20/htb-feline.html) |
| Hard | **FluJab** | 26 Jan 2019 | 待逐台审查 | openssl, wfuzz, cookies, python, scripting | [0xdf](https://0xdf.gitlab.io/2019/06/15/htb-flujab.html) |
| Hard | **FormulaX** | 09 Mar 2024 | 待逐台审查 | ubuntu, express, nodejs, python, socket-io | [0xdf](https://0xdf.gitlab.io/2024/08/17/htb-formulax.html) |
| Hard | **ForwardSlash** | 04 Apr 2020 | 待逐台审查 | ubuntu, php, vhosts, wfuzz, gobuster | [0xdf](https://0xdf.gitlab.io/2020/07/04/htb-forwardslash.html) |
| Hard | **Ghoul** | 04 May 2019 | 待逐台审查 | gobuster, hydra, zipslip, tomcat, docker | [0xdf](https://0xdf.gitlab.io/2019/10/05/htb-ghoul.html) |
| Hard | **Gofer** | 29 Jul 2023 | 候选库已有记录 | debian, samba, netexec, smbclient, smtp | [0xdf](https://0xdf.gitlab.io/2023/10/28/htb-gofer.html) |
| Hard | **Guardian** | 30 Aug 2025 | 候选库已有记录 | ubuntu, subdomain, ffuf, feroxbuster, php | [0xdf](https://0xdf.gitlab.io/2026/02/28/htb-guardian.html) |
| Hard | **Holiday** | 02 Jun 2017 | 待逐台审查 | nodejs, gobuster, dirsearch, burp, xss | [0xdf](https://0xdf.gitlab.io/2019/09/11/htb-holiday.html) |
| Hard | **Intense** | 04 Jul 2020 | 已有Lab | snmp, snmpwalk, sqli, injection, sqlite | [0xdf](https://0xdf.gitlab.io/2020/11/14/htb-intense.html) |
| Hard | **Intentions** | 01 Jul 2023 | 待逐台审查 | ubuntu, php, laravel, feroxbuster, image-magick | [0xdf](https://0xdf.gitlab.io/2023/10/14/htb-intentions.html) |
| Hard | **Intuition** | 27 Apr 2024 | 待逐台审查 | ffuf, subdomain, flask-unsign, flask, python | [0xdf](https://0xdf.gitlab.io/2024/09/14/htb-intuition.html) |
| Hard | **Joker** | 19 May 2017 | 待逐台审查 | udp, tftp, squid, http-proxy, foxyproxy | [0xdf](https://0xdf.gitlab.io/2020/08/13/htb-joker.html) |
| Hard | **Kotarak** | 23 Sep 2017 | 待逐台审查 | tomcat, feroxbuster, ssrf, msfvenom, war | [0xdf](https://0xdf.gitlab.io/2021/05/19/htb-kotarak.html) |
| Hard | **Lantern** | 17 Aug 2024 | 候选库已有记录 | python, flask, dotnet, blazor, blazor-traffic-processor | [0xdf](https://0xdf.gitlab.io/2024/11/30/htb-lantern.html) |
| Hard | **Mailroom** | 15 Apr 2023 | 候选库已有记录 | ubuntu, debian, feroxbuster, wfuzz, gitea | [0xdf](https://0xdf.gitlab.io/2023/08/19/htb-mailroom.html) |
| Hard | **Moderators** | 06 Aug 2022 | 候选库已有记录 | feroxbuster, wfuzz, fuzz, crackstation, filter | [0xdf](https://0xdf.gitlab.io/2022/11/05/htb-moderators.html) |
| Hard | **Monitors** | 24 Apr 2021 | 待逐台审查 | vhosts, wordpress, wpscan, wp-with-spritz, sqli | [0xdf](https://0xdf.gitlab.io/2021/10/09/htb-monitors.html) |
| Hard | **OneTwoSeven** | 20 Apr 2019 | 待逐台审查 | sftp, tunnel, ssh, chroot, vim | [0xdf](https://0xdf.gitlab.io/2019/08/31/htb-onetwoseven.html) |
| Hard | **Oouch** | 29 Feb 2020 | 候选库已有记录 | oauth, ftp, vsftpd, vhosts, csrf | [0xdf](https://0xdf.gitlab.io/2020/08/01/htb-oouch.html) |
| Hard | **Overflow** | 23 Oct 2021 | 待逐台审查 | ubuntu, cookies, padding-oracle, python, feroxbuster | [0xdf](https://0xdf.gitlab.io/2022/04/09/htb-overflow.html) |
| Hard | **Overgraph** | 30 Apr 2022 | 待逐台审查 | wfuzz, vhosts, feroxbuster, graphql, angularjs | [0xdf](https://0xdf.gitlab.io/2022/08/06/htb-overgraph.html) |
| Hard | **Oz** | 01 Sep 2018 | 待逐台审查 | api, sqli, hashcat, ssti, jinja2 | [0xdf](https://0xdf.gitlab.io/2019/01/12/htb-oz.html) |
| Hard | **Patents** | 18 Jan 2020 | 候选库已有记录 | upload, libreoffice, office, xxe, gobuster | [0xdf](https://0xdf.gitlab.io/2020/05/16/htb-patents.html) |
| Hard | **Phoenix** | 05 Mar 2022 | 待逐台审查 | wordpress, wpscan, wp-pie-register, wp-asgaros-forum, sqli | [0xdf](https://0xdf.gitlab.io/2022/06/25/htb-phoenix.html) |
| Hard | **Pikaboo** | 17 Jul 2021 | 待逐台审查 | debian, feroxbuster, off-by-slash, lfi, log-poisoning | [0xdf](https://0xdf.gitlab.io/2021/12/04/htb-pikaboo.html) |
| Hard | **Player** | 06 Jul 2019 | 待逐台审查 | vhosts, ssh, searchsploit, wfuzz, burp | [0xdf](https://0xdf.gitlab.io/2020/01/18/htb-player.html) |
| Hard | **Pollution** | 03 Dec 2022 | 候选库已有记录 | debian, redis, redis-cli, feroxbuster, ffuf | [0xdf](https://0xdf.gitlab.io/2023/07/01/htb-pollution.html) |
| Hard | **Pressed** | 03 Feb 2022 | 待逐台审查 | wordpress, uhc, burp, wpscan, totp | [0xdf](https://0xdf.gitlab.io/2022/02/03/htb-pressed.html) |
| Hard | **Quick** | 25 Apr 2020 | 候选库已有记录 | ubuntu, gobuster, vhosts, wfuzz, quic | [0xdf](https://0xdf.gitlab.io/2020/08/29/htb-quick.html) |
| Hard | **Race** | 02 Sep 2025 | 已有Lab | vulnlab, grav-cms, feroxbuster, phpsysinfo, password-reset | [0xdf](https://0xdf.gitlab.io/2025/09/02/htb-race.html) |
| Hard | **RainyDay** | 15 Oct 2022 | 候选库已有记录 | ffuf, subdomain, docker, container, feroxbuster | [0xdf](https://0xdf.gitlab.io/2023/02/18/htb-rainyday.html) |
| Hard | **Registry** | 19 Oct 2019 | 待逐台审查 | wfuzz, vhosts, gobuster, zcat, docker | [0xdf](https://0xdf.gitlab.io/2020/04/04/htb-registry.html) |
| Hard | **Resource** | 03 Aug 2024 | 候选库已有记录 | feroxbuster, ssh, ssh-certificate, phar, webshell | [0xdf](https://0xdf.gitlab.io/2024/11/23/htb-resource.html) |
| Hard | **Scavenger** | 17 Aug 2019 | 待逐台审查 | whois, sqli, injection, zone-transfer, exim | [0xdf](https://0xdf.gitlab.io/2020/02/29/htb-scavenger.html) |
| Hard | **Seventeen** | 28 May 2022 | 候选库已有记录 | feroxbuster, wfuzz, vhosts, exam-management-system, searchsploit | [0xdf](https://0xdf.gitlab.io/2022/09/24/htb-seventeen.html) |
| Hard | **Shrek** | 25 Aug 2017 | 待逐台审查 | php, gobuster, audacity, steganography, crypto | [0xdf](https://0xdf.gitlab.io/2020/07/22/htb-shrek.html) |
| Hard | **Snapped** | 23 Mar 2026 | 候选库已有记录 | ubuntu, nginx, ffuf, subdomain, feroxbuster | [0xdf](https://0xdf.gitlab.io/2026/04/01/htb-snapped.html) |
| Hard | **Snoopy** | 06 May 2023 | 候选库已有记录 | ubuntu, linux, bind, dns, feroxbuster | [0xdf](https://0xdf.gitlab.io/2023/09/23/htb-snoopy.html) |
| Hard | **Spider** | 29 May 2021 | 待逐台审查 | flask, python, flask-cookie, payloadsallthethings, ssti | [0xdf](https://0xdf.gitlab.io/2021/10/23/htb-spider.html) |
| Hard | **Spooktrol** | 26 Oct 2021 | 待逐台审查 | api, fastapi, python, feroxbuster, reverse-engineering | [0xdf](https://0xdf.gitlab.io/2021/10/26/htb-spooktrol.html) |
| Hard | **Static** | 19 Jun 2021 | 待逐台审查 | feroxbuster, vpn, openvpn, totp, fixgz | [0xdf](https://0xdf.gitlab.io/2021/12/18/htb-static.html) |
| Hard | **Store** | 28 Oct 2025 | 待逐台审查 | vulnlab, cyberchef, upload, feroxbuster, xor-encryption | [0xdf](https://0xdf.gitlab.io/2025/10/30/htb-store.html) |
| Hard | **Talkative** | 09 Apr 2022 | 待逐台审查 | wfuzz, jamovi, bolt-cms, feroxbuster, rocket-chat | [0xdf](https://0xdf.gitlab.io/2022/08/27/htb-talkative.html) |
| Hard | **Ten** | 24 Jul 2025 | 待逐台审查 | vulnlab, ubuntu, apache, feroxbuster, ffuf | [0xdf](https://0xdf.gitlab.io/2025/07/24/htb-ten.html) |
| Hard | **Tentacle** | 23 Jan 2021 | 待逐台审查 | dig, dns, dnsenum, vhosts, kerbrute | [0xdf](https://0xdf.gitlab.io/2021/06/19/htb-tentacle.html) |
| Hard | **Travel** | 16 May 2020 | 候选库已有记录 | ubuntu, vhosts, wfuzz, gobuster, wordpress | [0xdf](https://0xdf.gitlab.io/2020/09/12/htb-travel.html) |
| Hard | **Unbalanced** | 01 Aug 2020 | 候选库已有记录 | squid, http-proxy, foxyproxy, rsync, encfs | [0xdf](https://0xdf.gitlab.io/2020/12/05/htb-unbalanced.html) |
| Hard | **Unobtainium** | 10 Apr 2021 | 待逐台审查 | kubernetes, deb, package, electron, nodejs | [0xdf](https://0xdf.gitlab.io/2021/09/04/htb-unobtainium.html) |
| Hard | **Vessel** | 27 Aug 2022 | 候选库已有记录 | ffuf, nodejs, express, feroxbuster, git | [0xdf](https://0xdf.gitlab.io/2023/03/25/htb-vessel.html) |
| Hard | **Yummy** | 05 Oct 2024 | 候选库已有记录 | ics-py, jwt, rsa, crypto, feroxbuster | [0xdf](https://0xdf.gitlab.io/2025/02/22/htb-yummy.html) |
| Hard | **Zetta** | 31 Aug 2019 | 候选库已有记录 | ftp-bounce, rfc-2428, ipv6, rsync, credentials | [0xdf](https://0xdf.gitlab.io/2020/02/22/htb-zetta.html) |
| Hard | **Zipper** | 20 Oct 2018 | 待逐台审查 | zabbix, api, credentials, path-hijack, docker | [0xdf](https://0xdf.gitlab.io/2019/02/23/htb-zipper.html) |
| Insane | **Ariekei** | 18 Nov 2017 | 候选库已有记录 | vhosts, wfuzz, youtube, waf, feroxbuster | [0xdf](https://0xdf.gitlab.io/2022/04/20/htb-ariekei.html) |
| Insane | **Bookworm** | 27 May 2023 | 待逐台审查 | ubuntu, nodejs, express, xss, idor | [0xdf](https://0xdf.gitlab.io/2024/01/20/htb-bookworm.html) |
| Insane | **Brainfuck** | 29 Apr 2017 | 候选库已有记录 | vhosts, wordpress, ubuntu, wpscan, wp-support-plus | [0xdf](https://0xdf.gitlab.io/2022/05/16/htb-brainfuck.html) |
| Insane | **Corporate** | 16 Dec 2023 | 候选库已有记录 | ffuf, subdomain, sso, csp, content-security-policy | [0xdf](https://0xdf.gitlab.io/2024/07/13/htb-corporate.html) |
| Insane | **CrossFit** | 19 Sep 2020 | 候选库已有记录 | ftp-tls, openssl, wfuzz, vhosts, gobuster | [0xdf](https://0xdf.gitlab.io/2021/03/20/htb-crossfit.html) |
| Insane | **CTF** | 02 Feb 2019 | 候选库已有记录 | ldap, ldap-injection, second-order, second-order-ldap-injection, python-cmd | [0xdf](https://0xdf.gitlab.io/2019/07/20/htb-ctf.html) |
| Insane | **Derailed** | 19 Nov 2022 | 候选库已有记录 | ruby, rails, debian, ffuf, idor | [0xdf](https://0xdf.gitlab.io/2023/07/22/htb-derailed.html) |
| Insane | **Dyplesher** | 23 May 2020 | 候选库已有记录 | memcached, gobuster, gogs, git, git-dumper | [0xdf](https://0xdf.gitlab.io/2020/10/24/htb-dyplesher.html) |
| Insane | **Fatty** | 08 Feb 2020 | 候选库已有记录 | java, ftp, update-alternatives, java-jar, wireshark | [0xdf](https://0xdf.gitlab.io/2020/08/08/htb-fatty.html) |
| Insane | **Fingerprint** | 04 Dec 2021 | 待逐台审查 | ubuntu, ubuntu-1804, python, werkzeug, feroxbuster | [0xdf](https://0xdf.gitlab.io/2022/05/14/htb-fingerprint.html) |
| Insane | **Fulcrum** | 25 Nov 2017 | 候选库已有记录 | ubuntu, windows, feroxbuster, api, xxe | [0xdf](https://0xdf.gitlab.io/2022/05/11/htb-fulcrum.html) |
| Insane | **Jail** | 14 Jul 2017 | 候选库已有记录 | centos, nfs, feroxbuster, bof, source-code | [0xdf](https://0xdf.gitlab.io/2022/05/23/htb-jail.html) |
| Insane | **Kryptos** | 06 Apr 2019 | 待逐台审查 | gobuster, php, burp, mysql, wireshark | [0xdf](https://0xdf.gitlab.io/2019/09/21/htb-kryptos.html) |
| Insane | **Laser** | 08 Aug 2020 | 候选库已有记录 | ubuntu, jetdirect, pret, printer, crypto | [0xdf](https://0xdf.gitlab.io/2020/12/19/htb-laser.html) |
| Insane | **MagicGardens** | 18 May 2024 | 待逐台审查 | docker-registry, django, feroxbuster, python, flask | [0xdf](https://0xdf.gitlab.io/2025/02/08/htb-magicgardens.html) |
| Insane | **Mischief** | 07 Jul 2018 | 候选库已有记录 | ipv6, snmp, snmpwalk, enyx, command-injection | [0xdf](https://0xdf.gitlab.io/2019/01/05/htb-mischief.html) |
| Insane | **Ouija** | 02 Dec 2023 | 待逐台审查 | feroxbuster, burp, burp-proxy, subdomain, gitea | [0xdf](https://0xdf.gitlab.io/2024/05/18/htb-ouija.html) |
| Insane | **PikaTwoo** | 04 Feb 2023 | 待逐台审查 | debian, express, feroxbuster, modsecurity, waf | [0xdf](https://0xdf.gitlab.io/2023/09/09/htb-pikatwoo.html) |
| Insane | **PlayerTwo** | 14 Dec 2019 | 候选库已有记录 | vhosts, gobuster, wfuzz, twirp, proto3 | [0xdf](https://0xdf.gitlab.io/2020/06/27/htb-playertwo.html) |
| Insane | **Reddish** | 21 Jul 2018 | 待逐台审查 | node-red, nodejs, tunnel, php, redis | [0xdf](https://0xdf.gitlab.io/2019/01/26/htb-reddish.html) |
| Insane | **RegistryTwo** | 22 Jul 2023 | 待逐台审查 | ubuntu, ffuf, vhosts, nginx, java | [0xdf](https://0xdf.gitlab.io/2024/02/03/htb-registrytwo.html) |
| Insane | **Response** | 14 May 2022 | 候选库已有记录 | linux, ffuf, subdomain, feroxbuster, burp | [0xdf](https://0xdf.gitlab.io/2023/02/04/htb-response.html) |
| Insane | **Rope** | 03 Aug 2019 | 候选库已有记录 | directory-traversal, format-string, pwntools, bruteforce, pwn | [0xdf](https://0xdf.gitlab.io/2020/05/23/htb-rope.html) |
| Insane | **RopeTwo** | 27 Jun 2020 | 待逐台审查 | pwn, python, c, javascript, v8 | [0xdf](https://0xdf.gitlab.io/2021/01/16/htb-ropetwo.html) |
| Insane | **Scanned** | 29 Jan 2022 | 待逐台审查 | django, source-code, chroot, jail, sandbox-escape | [0xdf](https://0xdf.gitlab.io/2022/09/10/htb-scanned.html) |
| Insane | **Sink** | 30 Jan 2021 | 候选库已有记录 | gitea, haproxy, gunicorn, request-smuggling, localstack | [0xdf](https://0xdf.gitlab.io/2021/09/18/htb-sink.html) |
| Insane | **Skyfall** | 03 Feb 2024 | 待逐台审查 | feroxbuster, ffuf, subdomain, ssrf, minio | [0xdf](https://0xdf.gitlab.io/2024/08/31/htb-skyfall.html) |
| Insane | **Smasher** | 09 Jun 2018 | 待逐台审查 | bof, pwntools, timing-attack, padding-oracle, aes | [0xdf](https://0xdf.gitlab.io/2018/11/24/htb-smasher.html) |
| Insane | **Smasher2** | 01 Jun 2019 | 待逐台审查 | exploit, auth-bypass, logic-error, python, reference-counting | [0xdf](https://0xdf.gitlab.io/2019/12/14/htb-smasher2.html) |
| Insane | **Stacked** | 18 Sep 2021 | 候选库已有记录 | localstack, feroxbuster, wfuzz, vhosts, docker | [0xdf](https://0xdf.gitlab.io/2022/03/19/htb-stacked.html) |
| Insane | **Toby** | 06 Nov 2021 | 待逐台审查 | vhosts, wfuzz, wordpress, backdoor, wpscan | [0xdf](https://0xdf.gitlab.io/2022/04/16/htb-toby.html) |
| Insane | **WhiteRabbit** | 05 Apr 2025 | 候选库已有记录 | docker, lft, subdomain, ffuf, gophish | [0xdf](https://0xdf.gitlab.io/2025/12/13/htb-whiterabbit.html) |
| Insane | **Zero** | 12 Aug 2025 | 待逐台审查 | vulnlab, ubuntu, feroxbuster, htaccess, htaccess-file-read | [0xdf](https://0xdf.gitlab.io/2025/08/12/htb-zero.html) |

## OffSec Proving Grounds / PG Play 覆盖情况

### 社区 walkthrough 来源 A：TheNorthernLights/ProvingGrounds-Walkthroughs

- 仓库树中有 115 个机器目录。
- 其中 108 个机器名称已在当前候选库中出现；这只是名称覆盖，不代表 108 台均已完成逐台攻击链复核。
- 本轮补查了此前未进入候选库的 7 台 Linux 机器：BossPlayersCTF、DepthB2R、Five86.2、Geisha、Ha-natraj、KeyVault、PyExp。

| 机器 | 难度 | 公开攻击路径摘要 | 处理决定 |
|---|---|---|---|
| BossPlayersCTF | Easy | 多层 Base64 页面源码 → 隐藏 PHP endpoint → 命令注入 → SUID find | P3 观察：隐藏入口有发现价值，但攻击链短、利用直接 |
| DepthB2R | Easy | JSP 测试页直接命令执行 → 禁用 UFW → SSH reverse shell → sudo ALL | 排除优先队列：入口直接给命令执行，提权也没有学习深度 |
| Five86.2 | Intermediate | WordPress 用户口令破解 → 插件上传 RCE → MySQL 凭据 → PwnKit | P3：主要推进依赖口令暴力破解，Root 依赖旧本地 CVE |
| Geisha | Easy | Web 直接暴露 passwd/shadow → SSH 暴力破解 → SUID base32 读取 Root Key | P3：服务信息泄露值得参考，但 SSH 暴力破解是主要门槛 |
| Ha-natraj | Easy | `/console/file.php` 路径穿越 / LFI | 暂缓：当前公开 README 未覆盖完整利用和提权路径，证据不足 |
| KeyVault | Easy | 8080 面板默认凭据 → 参数/Token 信息泄露 → SSH | P3：默认凭据与直接泄露过于简单 |
| PyExp | Intermediate | MySQL Root 暴力破解 → Fernet 凭据解密 → SSH → 可编辑 sudo Python 脚本 | P3：MySQL 暴力破解占据入口，应用发现过程较弱 |

### 社区 walkthrough 来源 B：adarsh-hue799/pgplay-oscp-writeups

- 仓库记录 17 台 PG Play 机器，明确说明这些机器源自 VulnHub VM 并由 PG Play 托管。
- 因此它们可以作为 OSCP 风格练习参考，但不应误标为 OffSec 原创靶机。
- 新增可观察的 PG Play 补充候选：Katana、TRE:1、Blogger-1、JIS-CTF、Funbox: Rookie、EvilBox:1。

| 机器 | 难度 | 公开攻击路径摘要 | 处理决定 |
|---|---|---|---|
| Katana | Easy | FTP/SSH/多个 HTTP 端口 → CMS 默认凭据 → 文件上传 → Python capability | P2：多服务体验有价值，但默认凭据使入口较直接 |
| TRE:1 | Intermediate | 隐藏目录 → Adminer/MantisBT → 配置泄露 → DB/SSH 凭据 → 每秒 Cron | P1/P2：有较好的目录发现、数据库与后台任务关系；需进一步核实原题镜像与版本 |
| Blogger-1 | Intermediate | 隐藏 WordPress 路径 → wpDiscuz 上传绕过 → 编码凭据 → SSH → tar wildcard Cron | P2：可作 WordPress 多阶段参考，注意原题口令/插件版本 |
| JIS-CTF | Easy | HTML 源码隐藏凭据 → 受限区域文件上传 → PHP Shell → 凭据文件/SSH | P2：适合入门源码审查和上传流程 |
| Funbox: Rookie | Easy | Anonymous FTP → ZIP 口令破解 → SSH restricted shell → 明文 Root 凭据 | P3：口令破解与明文密码占比过高 |
| EvilBox:1 | Easy | PHP 文件扩展名枚举 → LFI 读取 SSH Key → 破解 Key passphrase → world-writable passwd | P3：有 LFI，但 Root 设计过于直接且依赖口令破解 |

### PG 官方平台访问边界

- OffSec 官方说明 PG Play / Practice 的机器 walkthrough 需要先启动机器后访问；官方帮助中心说明 PG Play 与 Practice 机器均有 walkthrough，但需要登录和消耗/使用相应访问额度。
- 因此，公开 GitHub 社区仓库不能被当成 PG 官方完整机器清单。后续还需继续寻找其他社区索引，并在有权限时按官方平台机器目录核对。

## 下一步审查队列

1. HTB 先处理 2025–2026 的待审查 Linux 机器，优先具有内部服务、代理、数据库、后台任务和真实多应用关系的候选。
2. 再按 Easy / Medium / Hard / Insane 补齐旧机器，排除纯暴力破解、容器逃逸和无意义单漏洞直达题。
3. PG 继续补充其他公开 PG Play / Practice walkthrough 索引；PG Play 中源自 VulnHub 的机器要标明原始来源。
4. 只有逐台阅读攻击链、核对现有 Lab、判断单机 Docker 边界后，才能将候选提升为 P1/P2 正式设计。

## 来源

- HTB community writeup index: https://github.com/momenbasel/htb-writeups
- PG Play community walkthroughs: https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs
- Additional PG Play OSCP writeups: https://github.com/adarsh-hue799/pgplay-oscp-writeups
- OffSec PG Play support: https://help.offsec.com/hc/en-us/articles/360048613751-Access-PG-Play