# BoardLight Web — 题解

> 本文件仅面向官方题解；玩家 Challenge 正文不包含本节内容。CI 构建、功能和漏洞路径的实测状态以 `labs/boardlight/README.md` 为准。

## 目标与参考

- 原题：HTB BoardLight（Easy, Linux）。
- 参考：https://0xdf.gitlab.io/2024/09/28/htb-boardlight.html
- 官方来源：https://www.hackthebox.com/machines/boardlight
- 目标：从公开站点发现实际的 CRM 管理系统，取得 Web 服务账户权限并读取 Web Flag。

## 发现路径

1. 首先访问 `boardlight.trytopwn.test`，正常浏览 `index.php`、`about.php`、`do.php` 和 `contact.php`，确认该入口是企业宣传站点。提交咨询表单只会写入业务消息，不是攻击入口。
2. 通过首页域名和 HTTP Host 虚拟主机枚举发现 `crm.boardlight.trytopwn.test`，在本地 hosts 中加入同一靶机地址。它的 Apache 虚拟主机指向真正的 Dolibarr Web 应用。
3. 查看 CRM 的公开版本信息，确认它运行原始 Dolibarr 17.0.0，而非后来的 24.x 预览版本。使用原题公开的默认凭据 `admin / admin` 登录，在系统的原生业务页面与 Website 模块中正常浏览。
4. 研究 CVE-2023-30253。这是 Website 模块 PHP 标签大小写检查问题：其过滤机制阻止部分小写标签形式，却未等价处理大小写变体。通过原生网站/页面编辑与动态内容功能验证 PHP 服务端执行（执行身份为 Apache 的 `www-data`，不使用模拟漏洞路由）。
5. 在对应 Web 服务权限下读取 `/var/lib/boardlight/web.txt`，提交 Web Flag。

## 根因与修复

风险在于把可编辑的页面模板当作不可执行的普通 HTML，同时以大小写敏感的关键字判断是否存在 PHP。防御上应升级应用、关闭或严格限制动态 PHP 页面编辑权限，并确保模板内容永远不会被作为可执行源码处理。

## 验收边界

该文档解释参考链与预期复现机制；是否完成 CMS 真实编辑、实际 PHP 执行和 Web Flag 读取，必须以对应的独立 CI/复测证据为准，不能只根据文件存在声称通过。
