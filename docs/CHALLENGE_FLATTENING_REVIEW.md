# Challenge 平面化与导入核查

本轮在 PR #250 的同一审查分支上，将所有玩家题目整理为 `challenges/<slug>/<标题>.md`。实际平台依据 AttackBox main 提交 `2cf49650cfce271643a52e506938166e3e401e5a` 的 Git 文件发现器和 Challenge 解析器核对。未修改 AttackBox 项目。

## 结果

- 185 份题面全部使用平面路径，每个目录只有一份正文。
- 迁移 107 份题面及 27 份同目录题解／说明；另将根目录非题目文档 DOCKER-SCOPE.md 移到 docs/CHALLENGE_DOCKER_SCOPE.md，避免被当作题目解析。
- 15 份题目使用平台不接受的 beginner/intermediate/advanced，已分别规范为 easy/medium/hard。
- 实际发现器发现 185 份，实际解析器成功解析 185 份，失败 0 份。
- 28 套已配置的题解同步检查通过；7 项题解同步单元测试通过；5 项 Artificial 发布测试以及 Titanic、Oouch、Code、CodePartTwo 的现有内容／发布校验通过。
- 迁移前后逐项核对 185 份题目的 Quiz title、answer、kind、match、lab，全部保持一致。原来有效的本地 Markdown 相对链接仍可解析。
- 已同步仓库里涉及原路径的生成器、工作流触发与提交路径、题解／发布测试、清单和文档引用。课程一致性检查通过，68 份改动工作流的 YAML 均解析通过，所有已有版本 Manifest 字节保持一致。
- 现有课程校验增加目录深度、slug 格式和同目录单正文检查；负向验证能够拒绝嵌套正文和同目录两份正文。

## 发布身份与验证边界

40 份旧题需要新的唯一目录 slug，主要是多个分类目录原先使用相同 Lab 名，以及 Soulmate 的一个目录原先包含两份正文。平台按父目录识别身份，已发布记录不能仅凭 Quiz 保持一致就推断自动迁移。请以本表或 catalog/challenge-path-migration.json 对照平台记录。本轮只修改仓库，未操作平台数据库、合并 PR 或发布镜像。

本轮变更以内容布局、元数据和引用为主，未新增靶机业务功能。全量实际解析通过不能替代运行时路由、原版探索面和全部 E2E。新的 CI 结果仍需按提交核对。

## 旧路径到新路径

| 原题面 | 新题面 | Lab |
| --- | --- | --- |
| `challenges/authentication/dog/blog-access.md` | `challenges/dog-blog-access/blog-access.md` | dog |
| `challenges/authentication/era-identity/Identity Recovery.md` | `challenges/era-identity/Identity Recovery.md` | era |
| `challenges/authentication/nodeblog-nosql/Backstage Pass.md` | `challenges/nodeblog-nosql/Backstage Pass.md` | nodeblog |
| `challenges/authentication/soulmate/CrushFTP Admin Access.md` | `challenges/soulmate-crushftp-admin-access/CrushFTP Admin Access.md` | soulmate |
| `challenges/code-execution/bashed/phpbash-webshell.md` | `challenges/bashed-phpbash-webshell/phpbash-webshell.md` | bashed |
| `challenges/code-execution/gavel-runkit/Gavel-Rules.md` | `challenges/gavel-runkit/Gavel-Rules.md` | gavel |
| `challenges/command-injection/cronos/net-tool.md` | `challenges/cronos-net-tool/net-tool.md` | cronos |
| `challenges/command-injection/down/tcp-shell.md` | `challenges/down-tcp-shell/tcp-shell.md` | down |
| `challenges/command-injection/nocturnal-backup/Nocturnal Backup.md` | `challenges/nocturnal-backup/Nocturnal Backup.md` | nocturnal |
| `challenges/command-injection/openadmin/ona-xajax-rce.md` | `challenges/openadmin-ona-xajax-rce/ona-xajax-rce.md` | openadmin |
| `challenges/command-injection/photobomb/image-conversion.md` | `challenges/photobomb-image-conversion/image-conversion.md` | photobomb |
| `challenges/command-injection/shocker/cgi-shellshock.md` | `challenges/shocker-cgi-shellshock/cgi-shellshock.md` | shocker |
| `challenges/command-injection/union/http-header-firewall.md` | `challenges/union/http-header-firewall.md` | union |
| `challenges/file-security/bountyhunter/xml-external-entity.md` | `challenges/bountyhunter-xml-external-entity/xml-external-entity.md` | bountyhunter |
| `challenges/file-security/conversor/Conversor Web.md` | `challenges/conversor/Conversor Web.md` | conversor |
| `challenges/file-security/down/source-review.md` | `challenges/down-source-review/source-review.md` | down |
| `challenges/file-security/forge/FTP File Read.md` | `challenges/forge-ftp-file-read/FTP File Read.md` | forge |
| `challenges/file-security/nibbles/my-image-upload.md` | `challenges/nibbles-my-image-upload/my-image-upload.md` | nibbles |
| `challenges/file-security/nodeblog-xxe/Paper Trail.md` | `challenges/nodeblog-xxe/Paper Trail.md` | nodeblog |
| `challenges/file-security/soulmate/PHP Webshell Upload.md` | `challenges/soulmate-php-webshell-upload/PHP Webshell Upload.md` | soulmate |
| `challenges/file-security/trick-file-disclosure/File Disclosure.md` | `challenges/trick-file-disclosure/File Disclosure.md` | trick |
| `challenges/file-security/usage/admin-avatar-upload.md` | `challenges/usage-admin-avatar-upload/admin-avatar-upload.md` | usage |
| `challenges/file-security/zipping-archive-exposure/Archive Exposure.md` | `challenges/zipping-archive-exposure/Archive Exposure.md` | zipping |
| `challenges/idor/cap-packet-drop/Packet-Drop.md` | `challenges/cap-packet-drop/Packet-Drop.md` | cap |
| `challenges/idor/era-archive/Archive Access.md` | `challenges/era-archive/Archive Access.md` | era |
| `challenges/idor/nocturnal-file-access/Nocturnal File Access.md` | `challenges/nocturnal-file-access/Nocturnal File Access.md` | nocturnal |
| `challenges/integrated/alert/Blind-Review.md` | `challenges/alert/Blind-Review.md` | alert |
| `challenges/integrated/cat-complete/Cat.md` | `challenges/cat-complete/Cat.md` | cat |
| `challenges/integrated/cronos/Cronos.md` | `challenges/cronos/Cronos.md` | cronos |
| `challenges/integrated/dog/Dog.md` | `challenges/dog/Dog.md` | dog |
| `challenges/integrated/down/Down.md` | `challenges/down/Down.md` | down |
| `challenges/integrated/era/Era.md` | `challenges/era/Era.md` | era |
| `challenges/integrated/forge/Forge.md` | `challenges/forge/Forge.md` | forge |
| `challenges/integrated/gavel-complete/Gavel-Complete.md` | `challenges/gavel-complete/Gavel-Complete.md` | gavel |
| `challenges/integrated/headless/Headless.md` | `challenges/headless/Headless.md` | htb-headless |
| `challenges/integrated/inject-spring-function/Cloud Storage RCE.md` | `challenges/inject-spring-function/Cloud Storage RCE.md` | inject |
| `challenges/integrated/nodeblog-complete/Ghost Session.md` | `challenges/nodeblog-complete/Ghost Session.md` | nodeblog |
| `challenges/integrated/precious/Precious.md` | `challenges/precious/Precious.md` | precious |
| `challenges/integrated/shared/Shared.md` | `challenges/shared/Shared.md` | shared |
| `challenges/integrated/soccer/Soccer.md` | `challenges/soccer/Soccer.md` | soccer |
| `challenges/integrated/soulmate/Soulmate.md` | `challenges/soulmate/Soulmate.md` | soulmate |
| `challenges/integrated/underpass/Underpass.md` | `challenges/underpass/Underpass.md` | underpass |
| `challenges/integrated/zipping-file-to-execution/File to Execution.md` | `challenges/zipping-file-to-execution/File to Execution.md` | zipping |
| `challenges/linux-privilege-escalation/bashed/root-cron.md` | `challenges/bashed-root-cron/root-cron.md` | bashed |
| `challenges/linux-privilege-escalation/bountyhunter/skytrain-eval.md` | `challenges/bountyhunter-skytrain-eval/skytrain-eval.md` | bountyhunter |
| `challenges/linux-privilege-escalation/cap-setuid/Setuid-Surprise.md` | `challenges/cap-setuid/Setuid-Surprise.md` | cap |
| `challenges/linux-privilege-escalation/cat-linux/Cat Operations.md` | `challenges/cat-linux/Cat Operations.md` | cat |
| `challenges/linux-privilege-escalation/conversor/Root Access.md` | `challenges/conversor-root-access/Root Access.md` | conversor |
| `challenges/linux-privilege-escalation/cronos/cron-audit.md` | `challenges/cronos-cron-audit/cron-audit.md` | cronos |
| `challenges/linux-privilege-escalation/dog/site-maintenance.md` | `challenges/dog-site-maintenance/site-maintenance.md` | dog |
| `challenges/linux-privilege-escalation/down/vault-recovery.md` | `challenges/down-vault-recovery/vault-recovery.md` | down |
| `challenges/linux-privilege-escalation/era-signer/Signature Audit.md` | `challenges/era-signer/Signature Audit.md` | era |
| `challenges/linux-privilege-escalation/forge/Remote Manage.md` | `challenges/forge-remote-manage/Remote Manage.md` | forge |
| `challenges/linux-privilege-escalation/gavel-user/Gavel-User.md` | `challenges/gavel-user/Gavel-User.md` | gavel |
| `challenges/linux-privilege-escalation/headless/Syscheck.md` | `challenges/htb-headless-syscheck/Syscheck.md` | htb-headless |
| `challenges/linux-privilege-escalation/nibbles/sudo-monitor.md` | `challenges/nibbles-sudo-monitor/sudo-monitor.md` | nibbles |
| `challenges/linux-privilege-escalation/nocturnal-ispconfig/Nocturnal ISPConfig.md` | `challenges/nocturnal-ispconfig/Nocturnal ISPConfig.md` | nocturnal |
| `challenges/linux-privilege-escalation/openadmin/nano-sudo.md` | `challenges/openadmin-nano-sudo/nano-sudo.md` | openadmin |
| `challenges/linux-privilege-escalation/photobomb/path-hijack.md` | `challenges/photobomb-path-hijack/path-hijack.md` | photobomb |
| `challenges/linux-privilege-escalation/shared-ipython/IPython Scheduled Startup.md` | `challenges/shared-ipython/IPython Scheduled Startup.md` | shared |
| `challenges/linux-privilege-escalation/shared-redis/Redis Lua Sandbox Escape.md` | `challenges/shared-redis/Redis Lua Sandbox Escape.md` | shared |
| `challenges/linux-privilege-escalation/shocker/sudo-perl.md` | `challenges/shocker-sudo-perl/sudo-perl.md` | shocker |
| `challenges/linux-privilege-escalation/soulmate/Erlang SSH.md` | `challenges/soulmate-erlang-ssh/Erlang SSH.md` | soulmate |
| `challenges/linux-privilege-escalation/trick-service-recovery/Service Recovery.md` | `challenges/trick-service-recovery/Service Recovery.md` | trick |
| `challenges/linux-privilege-escalation/underpass/mosh.md` | `challenges/underpass-mosh/mosh.md` | underpass |
| `challenges/linux-privilege-escalation/usage/7za-listfile.md` | `challenges/usage-7za-listfile/7za-listfile.md` | usage |
| `challenges/network-services/conversor/Conversor Access.md` | `challenges/conversor-access/Conversor Access.md` | conversor |
| `challenges/network-services/cronos/dns-discovery.md` | `challenges/cronos-dns-discovery/dns-discovery.md` | cronos |
| `challenges/network-services/down/ssh-credential.md` | `challenges/down-ssh-credential/ssh-credential.md` | down |
| `challenges/network-services/era-ftp/Credential Discovery.md` | `challenges/era-ftp/Credential Discovery.md` | era |
| `challenges/network-services/forge/SSH Foothold.md` | `challenges/forge-ssh-foothold/SSH Foothold.md` | forge |
| `challenges/network-services/soulmate/Erlang Credentials.md` | `challenges/soulmate-erlang-credentials/Erlang Credentials.md` | soulmate |
| `challenges/network-services/soulmate/SSH Foothold.md` | `challenges/soulmate-ssh-foothold/SSH Foothold.md` | soulmate |
| `challenges/network-services/underpass/snmp.md` | `challenges/underpass-snmp/snmp.md` | underpass |
| `challenges/network-services/union/ssh-credential-reuse.md` | `challenges/union-ssh-credential-reuse/ssh-credential-reuse.md` | union |
| `challenges/sql-injection/08-camera-database/pebbles.md` | `challenges/08-camera-database/pebbles.md` | pebbles |
| `challenges/sql-injection/09-intense/Intense.md` | `challenges/09-intense/Intense.md` | intense |
| `challenges/sql-injection/10-validation/Validation.md` | `challenges/10-validation/Validation.md` | validation |
| `challenges/sql-injection/11-usage/blind-recovery.md` | `challenges/11-usage/blind-recovery.md` | usage |
| `challenges/sql-injection/12-union-qualifier/uhc-qualifier.md` | `challenges/12-union-qualifier/uhc-qualifier.md` | union |
| `challenges/sql-injection/cronos/admin-access.md` | `challenges/cronos-admin-access/admin-access.md` | cronos |
| `challenges/sql-injection/gavel-pdo/Gavel-Sort-Order.md` | `challenges/gavel-pdo/Gavel-Sort-Order.md` | gavel |
| `challenges/sql-injection/shared-cookie/Checkout Cookie Injection.md` | `challenges/shared-cookie/Checkout Cookie Injection.md` | shared |
| `challenges/sql-injection/trick-payroll-records/Payroll Records.md` | `challenges/trick-payroll-records/Payroll Records.md` | trick |
| `challenges/sql-injection/zipping-broken-query/Broken Query.md` | `challenges/zipping-broken-query/Broken Query.md` | zipping |
| `challenges/ssrf/forge/Internal Portal.md` | `challenges/forge-internal-portal/Internal Portal.md` | forge |
| `challenges/startpoint/base/Base.md` | `challenges/base/Base.md` | base |
| `challenges/startpoint/bashed/Bashed.md` | `challenges/bashed/Bashed.md` | bashed |
| `challenges/startpoint/bike/Bike.md` | `challenges/bike/Bike.md` | bike |
| `challenges/startpoint/bountyhunter/BountyHunter.md` | `challenges/bountyhunter/BountyHunter.md` | bountyhunter |
| `challenges/startpoint/cursed-stale-policy/cursed-stale-policy.md` | `challenges/cursed-stale-policy/cursed-stale-policy.md` | cursed-stale-policy |
| `challenges/startpoint/devvortex/Devvortex.md` | `challenges/devvortex/Devvortex.md` | devvortex |
| `challenges/startpoint/editorial/editorial.md` | `challenges/editorial/editorial.md` | editorial |
| `challenges/startpoint/era-user/Local Access.md` | `challenges/era-user/Local Access.md` | era |
| `challenges/startpoint/funnel/Funnel.md` | `challenges/funnel/Funnel.md` | funnel |
| `challenges/startpoint/goodgames/GoodGames.md` | `challenges/goodgames/GoodGames.md` | goodgames |
| `challenges/startpoint/nibbles/Nibbles.md` | `challenges/nibbles/Nibbles.md` | nibbles |
| `challenges/startpoint/nocturnal-ssh/Nocturnal SSH.md` | `challenges/nocturnal-ssh/Nocturnal SSH.md` | nocturnal |
| `challenges/startpoint/openadmin/OpenAdmin.md` | `challenges/openadmin/OpenAdmin.md` | openadmin |
| `challenges/startpoint/photobomb/Photobomb.md` | `challenges/photobomb/Photobomb.md` | photobomb |
| `challenges/startpoint/shocker/Shocker.md` | `challenges/shocker/Shocker.md` | shocker |
| `challenges/startpoint/trick-marketing-access/Marketing Access.md` | `challenges/trick-marketing-access/Marketing Access.md` | trick |
| `challenges/startpoint/usage/Usage.md` | `challenges/usage/Usage.md` | usage |
| `challenges/xss/cat-contest/Cat Contest.md` | `challenges/cat-contest/Cat Contest.md` | cat |
| `challenges/xss/harbor-registry/Harbor-Lights.md` | `challenges/harbor-registry/Harbor-Lights.md` | django-debug-xss |
| `challenges/xss/headless/Report Review.md` | `challenges/htb-headless-report-review/Report Review.md` | htb-headless |
| `challenges/xss/wondercms-review/Sea-Glass.md` | `challenges/wondercms-review/Sea-Glass.md` | wondercms-xss |
