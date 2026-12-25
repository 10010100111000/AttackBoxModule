# Alert 渗透测试报告

> 测试范围：授权的 Alert 靶机实例，HTTP 8080/TCP。测试从未认证的外部访客视角开始，目标是验证内部资源的访问控制。测试结果仅适用于下文列出的靶机版本。

## 1. 信息收集

访问 `http://<靶机IP>:8080/`，首页是一个 Markdown 在线预览工具。导航栏中的 **Markdown Viewer**、**About** 和 **Contact** 分别提供文档上传、服务介绍和联系团队的功能。

首先查看页面及表单，而不是假设应用使用某个框架或存在某个漏洞：

```bash
export TARGET="http://<靶机IP>:8080"
curl -i "$TARGET/index.php"
curl -i "$TARGET/index.php?page=contact"
```

上传表单使用 `multipart/form-data` 向 `/visualizer.php` 提交名为 `file` 的文件。Contact 表单说明团队成员会定期审阅访客提交的消息，这意味着访客上传的文档不仅可能由自己打开，也可能在另一个用户的浏览器中打开。

由此确定两个值得检查的功能：

- Markdown 文档预览及分享：用户提交的数据如何进入 HTML 页面？
- 联系表单及后台审阅：受信任的审阅浏览器会不会处理访客控制的文档？

## 2. Markdown 预览与分享

先使用普通文档确认上传接口的使用方式。以下为人工检查命令，不冒充已经记录的测试终端输出。

```bash
printf '# Quarterly review\n\nThis is a Markdown document.\n' > note.md
curl -sS -F 'file=@note.md;type=text/markdown' \
  "$TARGET/visualizer.php" -o preview.html
grep -oE '/visualizer\.php\?link_share=[a-zA-Z0-9_.-]+\.md' preview.html
```

预览页面提供 Share Markdown 链接，`link_share` 参数引用服务器保存的文档。重新访问分享地址时，应用再次读取并渲染相同的文件，而不是复用上传者浏览器中的临时预览。

这使得用户控制的数据具有持久性。如果渲染结果被直接作为 HTML 插入页面，其中的活动内容就可能影响随后查看该文档的访问者。

通过隔离环境中的浏览器 E2E 测试，已经确认上传包含活动 HTML 的 Markdown 后，分享页面仍然保留了脚本相关内容。PHP 应用使用 Python-Markdown 3.7 将上传内容转换为 HTML，随后直接输出转换结果，没有执行 HTML 净化。

这里涉及的是存储型跨站脚本（Stored XSS），不是服务器端 PHP 代码执行。HTTP 客户端可以检查返回的 HTML，但不能单凭 `curl` 的响应证明 JavaScript 已在浏览器中执行。还需要验证实际浏览器行为。

## 3. 审阅流程与内部访问边界

Contact 表单接受邮箱和消息内容。提交后应用将消息交给后台审阅流程。后台浏览器打开有效的 Markdown 分享链接，因此存在一个跨用户的信任边界：普通访客控制文档内容，而审阅者在另一个安全上下文中加载该文档。

本靶机另有一个消息读取接口 `/messages.php`。该接口不在首页导航中；本次验证是在已知接口的条件下进行的，不能据此声称已通过目录枚举发现它。

对该接口发起直接请求：

```bash
curl -i "$TARGET/messages.php"
```

实际 E2E 断言外部请求返回 HTTP 403。这个结果表明，仅凭普通访客的网络位置，不能直接读取消息。

但接口的授权条件实际上只有请求来源地址是否为回环地址。审阅程序运行在靶机内部，它加载文档时使用本机 HTTP 服务。因此，即使界面上没有授权访客查看消息，访客控制的脚本仍可能在后台浏览器的同源上下文中访问该接口。

## 4. 端到端漏洞验证

在专用的隔离测试网络中，使用真实浏览器验证上述两个攻击面能否组合形成安全影响。验证过程包括：

1. 外部访客上传包含活动 HTML 的 Markdown。
2. 重新打开生成的分享地址，确认服务器保存并返回了相关内容。
3. 通过正常 Contact 表单提交分享链接。
4. 后台 Chromium 执行文档中的 JavaScript，从其本机访问上下文访问消息读取接口。
5. 消息读取接口处理文件名参数时没有限制解析后的目标路径必须位于消息目录中，该目录边界因此被绕过。
6. 测试接收端收到预期的 Web Flag，并与该实例的版本化 Flag 完整比对。

上述验证采用的是既有的、由授权测试代码明确指定的受保护文件路径，并非从公开页面逐步发现文件位置的黑盒测试。当前证据不能证明完全未知路径的外部访客能够自行定位该文件；这里不编造文件枚举结果或假设其他可读文件存在。

隔离测试的实际日志记录：

```text
[1/7] Public site and loopback-only message reader
[2/7] Upload Markdown containing active HTML
[3/7] Verify the stored Markdown share page
[4/7] Submit the share URL through the real Contact workflow
[5/7] Wait for target-local Chromium to execute XSS and read the real Flag
[6/7] Confirm the callback contained the exact instance Flag
PASS: stored XSS -> admin Chromium -> loopback traversal -> exact Web Flag
[7/7] Stop callback server
```

该证据表明测试确实通过了应用的上传、分享、消息提交及实际浏览器审阅流程，而非直接从容器读取 Flag。Flag 的具体值不在报告中公开。

## 5. 安全发现及影响

| 编号 | 发现 | 风险 | 验证状态 |
| --- | --- | --- | --- |
| ALT-01 | Markdown 渲染未隔离不受信任的 HTML（CWE-79） | 高（组合利用） | 已验证 |
| ALT-02 | 消息读取接口仅依赖回环来源判断访问权限 | 高（组合利用） | 已验证公开请求被拒绝、内部浏览器可访问 |
| ALT-03 | 消息文件读取缺少目录边界校验（CWE-22） | 高（组合利用） | 已验证指定受保护文件可被读取 |

风险评级按本靶机实际验证的机密性影响确定，不将各缺陷的组合影响重复计算为独立的高风险事件。

### ALT-01：存储型 XSS

服务允许用户上传 Markdown，扩展名和文件大小检查只能限制文件形式，不能确保内容安全。渲染器接受原始 HTML，应用将渲染结果直接插入页面，导致访客控制的脚本可以在以后打开同一文档的浏览器中运行。

影响：当站点内部审阅者打开分享地址时，脚本可以利用其浏览器的同源访问能力。直接证据来自隔离环境中的真实 Chromium 执行结果。

### ALT-02：访问位置被当作授权凭据

`messages.php` 仅判断请求是否来自本机回环地址，没有进一步验证该请求是否由获准读取消息的主体发起。

影响：本地浏览器是一个潜在的代理。外部访客若能影响它执行的脚本，原先仅允许本机请求的服务就可能通过浏览器被间接访问。

### ALT-03：目录遍历导致受保护文件读取

应用把请求中的文件名直接连接到消息目录，然后读取目标文件。缺少规范化后的路径检查及基于业务数据的访问授权。

影响：在请求通过来源检查后，可以访问消息目录之外、PHP 服务进程有权读取的文件。测试已证实指定 Web Flag 文件被读取。对其他文件的访问、任意代码执行、SSH 登录及系统权限提升均不属于本次证据确认的结论。

## 6. 修复建议及复测标准

| 修复 | 验收要求 |
| --- | --- |
| 对 Markdown 渲染结果进行基于允许列表的 HTML 净化，或禁用不可信原始 HTML | 普通 Markdown 正常显示；活动 HTML 不执行，分享功能保持正常 |
| 将不可信文档审阅环境与敏感服务隔离 | 审阅浏览器无法使用其位置或会话访问内部消息 API |
| 为消息接口实施主体与对象级授权 | 未授权请求无论来自外部还是回环地址均不能读取消息 |
| 用服务端消息 ID 映射实际文件，验证目标路径在允许目录内 | 合法消息可读取；越界路径及异常文件名被拒绝 |
| 最小化 Web 进程的文件访问权限 | 无关的敏感文件不向 Web 服务进程开放 |

复测应从全新靶机开始，以未认证访客的身份重复正常上传、分享和审阅操作，分别验证每项控制，并确认原有组合路径无法再读取受保护数据。

## 7. 验证依据和范围限制

- 源码基线：[`c79a32542e2c0869098371dbe2489cc3f85cf051`](https://github.com/10010100111000/AttackBoxModule/commit/c79a32542e2c0869098371dbe2489cc3f85cf051)。
- 实际 E2E：[GitHub Actions #50364114050](https://github.com/10010100111000/AttackBoxModule/actions/runs/50364114050)（成功），测试提交为 `8af851566aac0ec4c878333d5873af6e74028af4`。其 Alert 靶机文件与本报告源码基线逐文件哈希一致。
- 已登记镜像：`ghcr.io/10010100111000/attackbox-labs:alert-v1.0.0`；镜像摘要 `sha256:32dbf2f7fc0a2294ecf812ac90bb26ce976a6522d818cee57d54b97f63e70016`。发布记录：[GitHub Actions #50456879205](https://github.com/10010100111000/AttackBoxModule/actions/runs/50456879205)。该发布提交的 Alert 文件与本报告基线一致。
- 本次结论来自同版本靶机代码与真实隔离环境 CI 记录。未核实平台当前分配给玩家的实际镜像摘要和 VPN 回传条件，因此不能将隔离环境的通过结果表述为对当前线上实例的重新测试。
- 本靶机只有已验证的 Web 目标（Blind Review）；本报告不添加无证据支持的 User 或 Root 阶段。

