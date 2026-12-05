# HTB Sau — User 阶段题解

<!-- TTP-WRITEUP:COMMON:BEGIN -->
## 复现范围

本 Lab 只复现 HTB Sau 的 User 阶段：从公开的 Request Baskets 服务出发，借助其真实请求转发功能访问仅监听 loopback 的 Maltrail Web 应用，再利用 Maltrail 登录处理中的命令注入取得 `puma` 用户权限并读取 User Flag。

本次交付的终点是 `/home/puma/user.txt`。原机的 systemd/Pager Root 阶段没有实现，也没有 Root Flag、Root Challenge 或相应提权配置。因此，这是一台明确限定为 User 阶段的部分复现，不应描述成原机完整复刻。

## 服务与信任边界

- Request Baskets 1.2.1 通过 TCP/55555 对外提供正常的请求收集业务，包括创建 Basket、配置 Forward URL、接收请求、保存请求历史、代理转发响应和删除 Basket。
- Maltrail 的原生 Web Server 绑定在目标自身的 `127.0.0.1:80`。该端口不发布给外部学习者；从外部直接连接目标 TCP/80 应失败。
- Request Baskets 与 Maltrail 位于同一个目标网络命名空间。Basket 转发请求由 Request Baskets 进程发起，因此 Forward URL 中的 `127.0.0.1` 指向目标自身，而不是学习者的机器。
- Maltrail 由 Linux 服务账户 `puma` 运行。其登录处理中的 Shell 命令注入也继承 `puma` 身份。
- SSH 保留在 TCP/22，但本阶段的预期立足点来自 Maltrail 的命令执行，不依赖预置 SSH 密码。

## 真实组件与版本

Request Baskets 使用上游 v1.2.1 对应的固定 commit `a36e2ae402204050ce42a78d750785b4b10e7958` 构建。Maltrail 使用 FreeBSD 历史 ports distinfo 记录的 0.53 源码归档；Docker 构建会校验归档大小和 SHA-256。该历史归档内部的 `core/settings.py` 版本常量及页面 footer 仍显示 0.52。这一上游版本元数据差异被原样保留，没有修改应用源码伪装版本。

可对照阅读的实现位置：

- Request Baskets 的 UI：`web_index.html.go`、`web_basket.html.go`；Basket 转发逻辑：`baskets.go` 中的 `RequestData.Forward`，以及 `handlers.go` 中的 `AcceptBasketRequests`。
- Maltrail 的请求分发和 POST 处理：`core/httpd.py` 中的 `ReqHandler.do_POST` / `do_GET`；认证处理：`_login`。

## 普通业务验收范围

Request Baskets 不只是一个 SSRF 入口。其原生页面能够创建 Basket、展示 Basket、打开设置、修改转发目标、选择是否代理响应和是否扩展转发路径；请求进入 Basket 后会保留请求记录，页面还提供刷新、查看请求、删除请求和销毁 Basket 的操作。

Maltrail 保留原生页面资源、登录/session、trails 数据、统计和事件读取逻辑。镜像构建时使用随源码提供的静态 trail 数据离线生成真实 `trails.csv`，不依赖启动时访问外部 feed。CI 会检查页面和 JavaScript 资源、正常登录、session 身份、trails 数据以及登录后的 `/trails`、`/counts`、`/events` 业务路径。网络抓包 sensor 不启动；本 Lab 复现的是服务器端 Web 应用和目标攻击路径，不声称提供完整的实时 IDS 采集部署。
<!-- TTP-WRITEUP:COMMON:END -->

<!-- TTP-WRITEUP:STAGE:BEGIN puma-user -->
## 1. 枚举公开入口

从学习者视角开始，不预先假设内部监控应用的端口或地址。对目标进行常规端口枚举后，可以发现公开的 HTTP 请求收集服务位于 TCP/55555。浏览其页面，可以确认这是 Request Baskets，而不是专门为题目编写的利用页面。

首页允许创建新的 Basket。创建后打开该 Basket 页面，可以看到请求计数和设置入口。这个普通业务功能本身就是后续请求转发的配置位置。

## 2. 使用 Basket 的真实转发功能访问 loopback 应用

在 Basket 页面打开 **Settings**，设置：

- **Forward URL**：`http://127.0.0.1:80`
- 启用 **Proxy Response**
- 启用 **Expand Forward Path**

然后应用设置。访问：

```text
http://<TARGET>:55555/<BASKET>/
```

即可通过 Basket 获取 Maltrail 的原生首页。继续访问：

```text
http://<TARGET>:55555/<BASKET>/js/main.js
```

可以确认页面加载的是 Maltrail 原始 JavaScript 资源，而不是仿制的登录表单。直接从学习者一侧访问 `http://<TARGET>:80/` 应失败，因为 Maltrail 只监听目标自身的 loopback 地址。

这里的关键不是浏览器直接访问了内网，而是 Request Baskets 收到请求后，在服务器端构造新的 HTTP 请求并连接 Forward URL。其 `RequestData.Forward` 会解析配置的 Forward URL；启用 `Expand Forward Path` 后，会把 Basket 路径中额外的后缀追加到转发路径。因此，`/<BASKET>/login` 会被转发为内部应用的 `/login`，静态资源路径也能以相同方式访问。启用 `Proxy Response` 后，内部应用的响应会返回给外部请求者。

这构成 SSRF：由服务器发起请求，访问学习者无法直接连接的 loopback 服务，并将结果代理回来。

## 3. 检查 Maltrail 的正常登录流程

Maltrail 前端登录表单会向 `/login` 提交 `username`、`hash` 和 `nonce`。服务端的 `do_POST` 读取表单数据并交给 `do_GET` 处理；请求路径去掉首尾斜杠后，会映射到对应的内部处理方法，因此 `/login` 会调用 `_login`。

`_login` 会检查 nonce 是否已使用，并将提交的 hash 与配置中保存的密码摘要和 nonce 组合后计算的 SHA-256 值比较。正常凭据可以建立 session；错误凭据会得到 HTTP 401。这部分是原生认证逻辑，CI 也会实际完成一次正常登录，并通过 session 查询确认身份为 `admin`。

继续阅读 `_login` 可以发现，认证判断完成后，代码还会记录登录结果。记录日志时，程序把提交的 username 直接格式化进一条 `logger` 命令，再通过 `subprocess.check_output(..., shell=True)` 执行。问题出在这里：username 是外部输入，却在 Shell 解析之前被直接拼入命令字符串。

## 4. 利用失败登录中的命令注入取得 puma 执行权限

不需要通过认证。向 Basket 对应的 `/login` 路径发送一个故意无效的登录请求，并在 username 中闭合原命令里的双引号、追加命令，再注释掉原命令剩余部分：

```sh
curl -i -X POST "http://<TARGET>:55555/<BASKET>/login" \
  --data-urlencode 'username=probe"; id -un > /tmp/puma-proof; #' \
  --data-urlencode 'hash=invalid' \
  --data-urlencode 'nonce=unique-value'
```

这里的 username 会进入 Maltrail 的日志命令。双引号使输入结束原本的字符串参数，分号让 Shell 开始执行另一条命令，井号则注释掉原命令剩余部分。因为 Maltrail 的 Python 服务进程以 `puma` 运行，注入命令也以 `puma` 身份执行。

这个请求预期仍返回 HTTP 401：提供的 hash 无效，认证本身确实失败了。但失败响应并不会撤销已经发生的日志命令执行。判断利用是否成功，应检查命令产生的实际副作用或取得该身份下的 Shell，而不能只根据登录状态码判断。

实际交互时，可以把验证命令替换为连接到自己控制的监听端的反向 Shell 命令。取得 Shell 后先用 `id` 或 `id -un` 确认当前身份；预期结果是 `puma`，而不是 root。

## 5. 读取 User Flag

以 `puma` 身份读取其拥有的 Flag 文件：

```sh
cat /home/puma/user.txt
```

文件由 `puma` 所有，权限为 `0400`。提交完整 Flag，即完成本 Lab 当前开放的唯一阶段。

独立 E2E 不通过容器挂载或 Docker exec 直接取 Flag 冒充玩家利用。测试客户端从公开的 Request Baskets 入口发起请求，触发真实 Maltrail 登录处理中的 Shell 命令；注入命令再将执行身份和读取到的 Flag 发送到独立回调接收端。接收端只比较 Flag 的 SHA-256 和执行身份，CI 日志不会打印 Flag 明文。

## 漏洞根因与修复

Request Baskets 的转发能力意味着服务端可以访问其网络可达范围内的目标。生产系统若需要提供类似功能，应限制允许访问的 scheme、主机和端口；对 DNS 解析后的所有 IPv4/IPv6 地址拒绝 loopback、link-local、私有及其他不应访问的地址；并在重定向的每一跳重新执行校验，避免只检查原始 URL 字符串而被解析差异或 DNS rebinding 绕过。还应在网络层限制服务的出站范围。仅靠在 URL 文本中搜索 `127.0.0.1` 或 `localhost` 不足以建立安全边界。

Maltrail 的根因是把不可信 username 拼进 Shell 命令并启用 `shell=True`。正确修复是不要通过 Shell 记录认证事件：优先使用 Python logging；若必须调用系统 `logger`，应使用参数数组并以 `shell=False` 执行，让 username 始终作为一个普通参数传递，而不是 Shell 语法的一部分。单纯过滤几个分号或引号无法可靠覆盖 Shell 的完整语法。

此外，Web 服务应始终以完成业务所需的最低权限运行。当前 Lab 将 Maltrail 作为 `puma` 运行，因此命令注入只能获得该服务账户权限；这并不能消除命令注入，但限制了漏洞影响范围。

## 验收边界

Sau User-stage acceptance 工作流验证了正常 Basket 创建、配置、转发、请求历史与删除；外部无法直接连接 Maltrail loopback 端口；Basket 可以访问真实 Maltrail 页面、静态资源和登录路径；正常登录/session、静态 trails 数据及 dashboard 的 `/trails`、`/counts`、`/events` 路径可用；最后通过失败登录中的真实命令注入，以 `puma` 身份读取并验证固定版本的 User Flag。

本 Lab 到此结束。原机 Root/systemd Pager 阶段明确不在本次范围内。
<!-- TTP-WRITEUP:STAGE:END puma-user -->
