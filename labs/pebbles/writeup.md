# PG Pebbles — 整机参考

Pebbles 的主要攻击路径围绕 ZoneMinder 1.29.0 的日志查询 SQL 注入展开：发现隐藏的 `/zm/` 管理界面，确认 `limit` 参数存在堆叠查询注入，通过 MySQL 文件操作写入 PHP 命令入口，再利用 MySQL UDF 取得容器内最高权限。

这台机器只有一个最终目标，即读取 `/root/proof.txt`。FTP、SSH 和 Tomcat 是服务枚举的一部分，不需要为它们虚构额外的 Flag 阶段。

本 Lab 使用真实 ZoneMinder 1.29.0、MySQL 5.7、Apache/PHP 和 Tomcat 9.0.30。原题的 Pebbles 首页源码未公开，因此当前 80 端口页面是行为重建；不要将其描述为原始 OffSec 页面。

完整的玩家解题步骤、SQL 请求、PHP 文件写入、UDF 编译与传输、MySQL 插件注册、权限机制和修复建议，见 [Camera Database — Writeup](../../challenges/camera-database/writeup.md)。

## 参考资料

- ZoneMinder 1.29.0：[上游源码](https://github.com/ZoneMinder/zoneminder/tree/v1.29.0)。
- Ubuntu：[CVE-2016-10204](https://ubuntu.com/security/CVE-2016-10204)。
- Exploit-DB：[41239 — ZoneMinder SQL Injection](https://www.exploit-db.com/exploits/41239)。
- Juan Nemiña：[Pebbles — Proving Grounds](https://www.juannemina.com/writeups/pebbles-proving-grounds/)。
- The Open Door：[Pebbles](https://theopendoor.jaimecarmena.es/en/pebbles.html)。
