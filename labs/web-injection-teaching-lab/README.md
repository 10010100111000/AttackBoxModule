# Northstar Supply — Web Injection Teaching Lab

## 范围与来源

这是以 Northstar 采购与商品管理业务为背景的**原创教学应用**，并非对某一台 HTB/OffSec 靶机的复刻。应用代码为仓库内 PHP 7.4 实现，使用固定的 Apache 与 MariaDB 组件。不得将整台应用的行为宣传为某个官方 CVE 的完整复刻。

- 运行：`Dockerfile` 与 `scripts/entrypoint.sh`，一台容器内运行 Apache、MariaDB 和 PHP。
- 公开业务：商品检索与详情、客户登录和订单、客服提交、配送文档、帮助中心。
- 工作人员业务：商品编辑与缩略图、库存调整、客服队列、报表与模板、员工目录、供应商 XML 导入。
- 数据真值：`database/schema.sql`、`database/allocator.sql`、`seed/`；版本化答案：`flags/releases/1.0.0.json`。
- 后台测试账户仅供独立专项练习使用，账户身份不代表可绕过其他业务授权。

## 源码与玩家侧核对地图

以下“玩家验证”是**待执行的测试设计**，不能当成已通过的 E2E 证据。

| 学习目标 | 现有实现 | 玩家侧检查 |
| --- | --- | --- |
| 商品 SQL 注入 | `public/index.php`、`database/schema.sql` 中的内部审核记录及受限 DB 账户 | `tests/business-checkpoints-player.sh` |
| 目录遍历 | `public/documents.php`、`seed/audit/archive-review.txt` | `tests/business-checkpoints-player.sh` |
| 供应商 XXE | `public/admin/import-order.php`、`seed/audit/receiving-review.txt` | `tests/business-checkpoints-player.sh` |
| Twig 对象访问 | `public/admin/email-preview.php`、`app/bootstrap.php` | `tests/business-checkpoints-player.sh` |
| 二阶 SQL 注入 | `public/support.php`、`public/admin/support-queue.php` | `tests/second-order-and-deserialization-player.sh` |
| PHP 旧备份反序列化 | `public/account/preferences.php`、`app/bootstrap.php` | `tests/second-order-and-deserialization-player.sh` |
| XPath 查询 | `public/admin/staff-directory.php`、`seed/documents/staff-directory.xml` | `tests/second-order-and-deserialization-player.sh` |
| 图片处理命令替换 | `public/admin/product-edit.php` | `tests/image-command-player.sh` |
| Apache 文件访问控制 | `config/000-default.conf`、`seed/product-files/private/` | `tests/apache-access-player.sh` |
| CGI 响应处理器 | `cgi-bin/supplier-label-preview.cgi`、Apache 原始预览配置 | `tests/apache-access-player.sh`，由正常后台上传准备预览 |
| 旧版公式行为 | `app/ReportFormulaCalculator.php`、`public/admin/sales-report.php` | `tests/formula-parser-player.sh` |
| 存储型 XSS | `public/support.php`、`public/admin/support-queue.php` | `tests/xss-idor-player.sh`（HTTP 中原始标记，浏览器执行仍待验收） |
| 对象级越权 IDOR | `public/account/index.php`、`public/account/order-detail.php` | `tests/xss-idor-player.sh`（独立账户比较） |
| 登录跳转 Open Redirect | `public/account/login.php` 的 return-to 参数 | `tests/login-redirect-player.sh` |

此外，`tests/smoke.sh` 覆盖旧版 Apache 代理请求拆分、上传处理差异、PHAR、SQL 时间/布尔盲注及多项数据库最小权限边界。现有 smoke 有目标容器内部检查，**不能据此宣布这些技能已由独立攻击端验收**。

## 交付与真实性门禁

- `tests/contract-check.py` 只验证 Flag/Seed/Quiz 静态一致性，以及 Question 的路径和答案契约；不验证真实利用。
- `.github/workflows/web-injection-teaching-lab.yml` 需手动触发，且显式输入 `g35_review_passed=true`，否则构建和攻击路径工作不会启动。
- **G3.5 当前未 PASS**：尚需用独立证据确认组件固定版本、正常商品/订单/库存和后台操作、Apache 处理器条件、数据与权限、全部开放目标的首次启动可达性，以及镜像无额外权限/服务依赖。
- 每次修改 `Dockerfile`、运行时源码、Seed、Flag 或漏洞行为后，应重新核对 G3.5，不沿用上一提交的结论。
- 正式玩家验证必须从一个全新实例的外部非特权客户端运行；原有 smoke 中的 `docker exec` 只用于工程内部检查，不作为玩家 Flag 取证。
- 前端和导航还须在实际浏览器中审查，当前**无浏览器视觉验收**。
- 当前新增三项机制仅完成源码与测试脚本接入；存储型 XSS 尚无真实浏览器脚本执行证据。当前未有该分支对应的新鲜构建、运行、E2E 或发布镜像证据，`catalog/web-curriculum.json` 的 `validated_skills` 必须保持空，`catalog/lab-images.json` 保持 `unpublished`。

## 最小复现入口（仅用于 G3.5 放行后的正式验收）

```sh
python3 labs/web-injection-teaching-lab/tests/contract-check.py
# 手动确认 G3.5 PASS 后再执行 workflows 中的 Docker 构建与玩家 E2E。
```

不要在生产环境暴露这些故意保留的不安全功能。
