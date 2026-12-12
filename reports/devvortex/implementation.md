# Devvortex — Implementation Notes

## Lab 基线

- 首次引入 Devvortex 实际靶机实现：`7fad2dccbbc773212939d997b41415ccb02d30cc`（2026-11-15 12:57:23 UTC），当时位于 `challenges/startpoint/devvortex/`。
- 目录迁移至当前 `labs/devvortex/`：`59e0f56fb18c51f59a0ffff35902061d80f977ea`（2026-11-15 17:57:37 UTC）；这是路径迁移，不是 Lab 首次引入。
- Web-only 完整攻击链最初完成提交：`cf2c1f9d12fec0b59205ee8583a477e311401a00`（2026-11-27）。
- 公开企业网站恢复与表单验收：PR #176。
- TTP 域名替换与五个公开页面的导航/表单验收：PR #187。
- 当前 PR：[#273](https://github.com/10010100111000/AttackBoxModule/pull/273)。

## 域名与虚拟主机

使用两个简短主机名，共享同一个 HTTP 端口：

| 角色 | Host |
|---|---|
| 公开企业网站 | `devvortex.test` |
| 隐藏 Joomla 站点 | `dev.devvortex.test` |

只保留一个有业务含义的 `dev` 标签，不再使用 `dev.devvortex.trytopwn.test` 这种额外叠加的名称。

Nginx 依据 HTTP Host 选择虚拟主机。Challenge 只给目标 IP，不提供公开或隐藏主机名，也不要求玩家预先配置 hosts；虚拟主机发现本身属于侦察任务。准确名称只出现在玩家完成发现后使用的 Writeup、Lab 运行说明和测试代码中。

## Joomla 发行包与正常组件

- 基础系统：Ubuntu 22.04。
- Joomla：官方 4.2.6 Full Package。
- 官方下载地址：`https://downloads.joomla.org/cms/joomla4/4-2-6/Joomla_4.2.6-Stable-Full_Package.tar.gz?format=gz`。
- Dockerfile 对官方归档执行 MD5 校验：`e01705da3de1a541d2b3c07791968e01`。
- Web 服务：Nginx + PHP 8.1-FPM。
- 数据库：MariaDB，仅监听 loopback。
- Joomla API、管理员界面、Cassiopeia 模板编辑器和 PHP-FPM 均使用真实组件，不使用模拟接口。

Joomla 官方 4.2.6 包含 `robots.txt.dist`，其标准规则列出 `/administrator/` 与 `/api/` 等目录。由于当前 Lab 使用脚本初始化数据库而非运行完整网页安装器，Dockerfile 将该文件部署为实际可访问的 `robots.txt`，保持正常安装后的目录发现行为。

## 文件权限与模板编辑边界

原题公开资料指出模板目录中并非所有文件都可写，index.php 与 error.php 存在权限差异。当前实现将 Joomla 应用代码设为 root:www-data 只读，将运行时数据目录设为 www-data 可写，并明确设置：

| 文件 | Owner:Group | Mode | 目的 |
|---|---|---:|---|
| Joomla 根目录 index.php | root:www-data | 0644 | PHP-FPM 可读，不可由 Web 用户修改 |
| Cassiopeia index.php | root:www-data | 0644 | 保留模板主文件只读边界 |
| Cassiopeia error.php | www-data:www-data | 0640 | 后台模板编辑器可以保存本题实际使用的错误模板 |
| configuration.php | root:www-data | 0640 | PHP-FPM 可读，Web 用户不可修改 |

运行时可写目录：`cache`、`administrator/cache`、`tmp`、`administrator/logs`。启动脚本会校验关键文件的实际 owner/group/mode。

模板编辑器本身是正常 Joomla 管理功能，不是匿名 RCE 漏洞。利用前提是先通过配置泄露和凭据复用取得具有模板编辑权限的账户。E2E 使用 `error.php`，并验证保存成功及 HTTP 执行身份。

当前 E2E 的模板触发方式是直接请求 `/templates/cassiopeia/error.php?cmd=...`。独立攻击客户端把处理代码插在原有 `defined('_JEXEC') or die;` 检查之前，因此该直接请求已通过真实 PHP-FPM 验证。部分原题 Writeup 使用 404 页面触发错误模板；本 Lab 的专项 Writeup 明确说明了两者差异，以当前镜像实际验证的直接请求为准。

## 公开网站重建来源

原 HTB 私有网站源码不可用。当前公开企业展示页使用公开 Esigned HTML 模板重建，并保留原始模板的 html.design attribution：

- Source mirror: [doniyor1819/esigned-html](https://github.com/doniyor1819/esigned-html)
- Pinned commit: `a836d9c332147480833623df45ee0a7470f7160f`
- Owl Carousel 2.3.4 pinned revision: `af851f9b567630d115930abd5480ffebccc72372`

重建后的公开页面包括 index、about、do、portfolio 和 contact。将模板中的通用 demo@gmail.com 替换为 hello@devvortex.test，使玩家可以从正常的业务联系信息推断基础域名；Challenge 本身不直接提供任何主机名。导航、静态资源、newsletter 表单、contact 表单和无效输入拒绝由独立 smoke 测试验证。表单将记录写入文档根目录之外的 JSONL 文件；不声称实现邮件发送或真正的 newsletter 投递。

## 玩家侧 E2E 的侦察起点

E2E 从目标 IP 开始，不预先配置公开或隐藏主机名，也不为目标容器添加 DNS network alias。独立攻击容器首先向目标 IP 发起普通 HTTP 请求，由默认公开虚拟主机返回 Contact 页面；攻击端从 `hello@devvortex.test` 提取基础域名，再对同一个 IP 发送不同 HTTP Host 请求，发现 `dev.devvortex.test`。该发现步骤由 `labs/devvortex/tests/vhost-discovery.py` 执行，结果传给后续攻击客户端；不通过目标容器内部查询获取隐藏主机名。

## Flag 与攻击者边界

- 单台 Ubuntu 目标容器。
- 一个随机、版本化的 Web Flag，安装到 `/home/www-data/user.txt`。
- Flag 由版本 Manifest、靶机种子文件和 Challenge 答案同步。
- 独立攻击客户端通过 HTTP 完成配置泄露、管理员登录、模板编辑、www-data 身份验证和精确 Flag 回读。
- 攻击者不挂载目标文件系统、不使用 Docker socket、不调用 docker exec。
- 当前 Challenge 目标到 www-data 为止；不包含 SSH、logan、Apport 或 Root Flag。
