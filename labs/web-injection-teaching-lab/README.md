# Northstar Supply — Web Injection Teaching Lab

## 范围与来源

这是以 Northstar 采购与商品管理业务为背景的**原创教学应用**，并非对某一台 HTB/OffSec 靶机的复刻。应用代码为仓库内 PHP 7.4 实现，使用固定的 Apache 与 MariaDB 组件。不得将整台应用的行为宣传为某个官方 CVE 的完整复刻。

- 运行：`Dockerfile` 与 `scripts/entrypoint.sh`，一台容器内运行 Apache、MariaDB 和 PHP。
- 公开业务：商品检索与详情、客户登录和订单、客服提交、配送文档、帮助中心。
- 工作人员业务：商品编辑与缩略图、库存调整、客服队列、报表与模板、员工目录、供应商 XML 导入。
- 数据真值：`database/schema.sql`、`database/allocator.sql`、`seed/`；版本化答案：`flags/releases/1.0.0.json`。
- 后台测试账户仅供独立专项练习使用，账户身份不代表可绕过其他业务授权。

## 源码与玩家侧核对地图

下表列出源码与玩家侧验证入口。最新专项 CI 已运行这些脚本；各脚本的断言范围仍以其实际实现为准。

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
- `.github/workflows/web-injection-teaching-lab.yml` 使用手动触发；当前 workflow 没有 `g35_review_passed` 输入项。提交 `c41a628` 的专项构建与测试 [run 52152588845](https://github.com/10010100111000/AttackBoxModule/actions/runs/52152588845) 通过；静态契约 [run 52152579554](https://github.com/10010100111000/AttackBoxModule/actions/runs/52152579554) 通过。
- 专项 CI 检查固定 Apache/MariaDB 版本、单容器启动与健康、正常业务、部分外部 HTTP 玩家路径以及容器内工程检查。它没有覆盖全部开放目标的独立攻击端完整取证，也没有提供浏览器视觉验收；存储型 XSS 脚本只检查 HTTP 输出，尚未以真实浏览器证明执行。
- G3.5 的正式审查结论尚未记录为 PASS。修改 Dockerfile、运行时源码、Seed、Flag 或漏洞行为后，需要按新提交重新核对组件、业务、权限、目标可达性和部署约束。
- 启动时的文件操作恢复会输出 JSON 摘要；恢复失败会报错并阻止服务启动。尚需规定运维日志保留、故障处理步骤，以及序列分配器和 journal 表的长期生命周期。
- 当前分支尚未合并或发布正式镜像；不得将专项 CI 成功写成生产发布或完整玩家验收。
## 最小复现入口（仅用于 G3.5 放行后的正式验收）

```sh
python3 labs/web-injection-teaching-lab/tests/contract-check.py
# 手动触发专项 workflow，并核对本次提交的 G3.5 证据与玩家侧结果。
```

不要在生产环境暴露这些故意保留的不安全功能。
