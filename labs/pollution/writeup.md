# HTB Pollution — 官方题解母稿

<!-- TTP-WRITEUP:COMMON:BEGIN -->
## 环境、入口与重建边界

Pollution 是一台 HTB Hard Linux 靶机。本 Lab 将公开可观察的业务、服务边界与攻击链重建为一个 Debian 11 Bullseye 目标容器。三个 HTTP 虚拟主机分别为：

- Collect 主站：collect.trytopwn.test
- 员工论坛：forum.collect.trytopwn.test
- 开发者门户：developers.collect.trytopwn.test

将三个主机名都解析到当前靶机 IP。目标对外提供 HTTP/80、SSH/22 与需要认证的 Redis/TCP 6379。Redis 是本题的玩家可达服务；PHP-FPM 的 victor Pool（127.0.0.1:9000）和内部 Node API（127.0.0.1:3000）仅监听目标容器回环地址，不应从攻击端直接访问。

普通业务入口是 Collect 的注册、登录、服务介绍和联系页面；论坛使用真实 MyBB 1.8.32，具备会员注册、登录、版块、主题和受权限检查的附件下载；开发者门户具有 Apache Basic Auth、独立应用登录、项目、文档和集成状态页面。内部 API 通过 Collect 管理界面的 XML 代理访问。

本重建的技术边界必须如实区分：

- MyBB 1.8.32 使用上游固定提交构建；原机 MyBB 精确补丁版本没有独立确认。
- 原始 Collect 与 Developers 完整源码未公开恢复。两个站点的普通业务界面按公开观察重建，但 PHP XML 解析、Redis Session、PHP-FPM、FastCGI 与 Node.js 均为真实组件和真实协议。
- 原始 Node package-lock 未恢复。Node.js 16.20.2 与 Lodash 4.17.4 是本重建明确固定的受影响版本，不宣称它们就是原机锁文件中的精确版本。
- 最后的 Root 只发生在隔离目标容器内部。容器 UID 0 不等于宿主机 Root。

完整攻击路径不是单一漏洞：员工论坛中的真实 Burp 历史附件暴露了角色管理请求；XML 外部实体泄露应用配置；Redis Session 被改写后可在开发者门户重放；PHP 动态 include 允许 PHP Filter Chain；独立 FastCGI Pool 暴露了不同 UID 的执行上下文；最后，Node.js 服务端 Prototype Pollution 影响真实 child_process Gadget。

## 服务与身份边界

普通 PHP 请求由 www-data Pool 处理，该 Pool 通过 Unix Socket 接收 Apache 请求。另一个名为 victor 的 PHP-FPM Pool 使用 UID/GID 1002，并只监听 127.0.0.1:9000。内部 Node API 运行在容器 Root 身份下，只监听 127.0.0.1:3000。Redis 使用 AUTH，且被 PHP Session Handler 使用。

玩家需要从 HTTP 业务入口逐步发现这些边界。不能把从镜像、Manifest 或 CI 环境直接读取 Flag 当作玩家取旗过程；本题解只描述通过实际业务与协议得到的结果。
<!-- TTP-WRITEUP:COMMON:END -->

<!-- TTP-WRITEUP:STAGE:BEGIN web-flag -->
## 第一阶段：开发者门户 Web Flag

### 从普通业务进入员工论坛

先对目标进行端口和服务枚举，确认 HTTP、SSH 与 Redis 服务。访问 Collect 主站，完成普通账户注册与登录。不要因为页面展示了 API 管理功能，就假设该接口对匿名用户开放；先按真实业务建立账户，再观察可访问的功能边界。

员工论坛是另一个虚拟主机。使用正常注册流程创建论坛会员并登录，进入员工讨论版块。主题 “I had problems with the Pollution API” 包含一个 Burp Suite 历史附件。该附件必须通过 MyBB 的 attachment.php 下载；uploads 目录下的原始文件不允许直接静态读取。这个区别很重要：论坛的附件权限检查是真实业务流程的一部分，不能把附件文件路径直接当成公开 URL。

解码 Burp XML 中的请求记录，可以看到 Collect 角色管理接口的历史请求，其中包含一个集成令牌。使用当前 Collect 会话，把记录中的令牌提交给角色管理端点。服务端会将当前用户角色改为 admin，并把新角色写回 Session 与数据库。随后，Collect 的管理页面和 XML API 代理才对该账户开放。

这一步反映了业务授权设计的缺陷：一个可从普通员工附件中取得的静态集成令牌，能够改变调用者自己的角色。令牌没有绑定到受信任的服务身份，也没有把“员工账户”和“管理操作”分离。真实系统应使用短时、按用途和主体绑定的服务凭证，并在服务端独立校验调用者是否有权执行角色变更。

### Blind XXE：从 XML 代理读取应用配置

管理页面提供 XML 格式的 API 请求代理。后端使用 PHP SimpleXML 解析用户提供的 XML，并启用了实体替换与 DTD 加载选项。该解析配置允许 XML 文档引用外部 DTD 与外部实体。

这里不是简单地让解析器显示一个实体值。利用参数实体和外部 DTD，可以让目标服务器主动访问攻击端提供的 DTD，再把读取文件的结果编码后通过第二次 HTTP 请求带外传回。由于 API 响应本身不回显文件内容，这属于 Blind XXE / OOB XXE。

例如，外部 DTD 的关键逻辑是让 XML 解析器读取本地配置文件，并将其 Base64 内容放进回调 URL。读取到的 Collect 配置包含数据库连接凭据、角色管理令牌以及 Redis Session Handler 的连接参数。随后对开发者门户的 Apache htpasswd 文件重复一次 XXE 读取，可以得到 APR1 密码哈希。APR1 对应 Hashcat 的 1600 模式；例如把读取到的哈希保存为一行文件后，使用常见字典离线恢复 Basic Auth 口令：

~~~bash
hashcat -m 1600 developer.htpasswd /usr/share/wordlists/rockyou.txt
~~~

应将 Base64 解码后再分析，而不是把回调中的编码文本直接当作凭据。

根因是应用把不可信 XML 交给允许加载外部 DTD 和实体的解析器。修复时应禁用 DTD、外部通用实体和参数实体；对不需要 XML 的功能优先使用 JSON；不要仅靠过滤 XML 字符串来防护。若业务确实需要 XML，应使用明确限制外部资源访问的解析配置，并为解析器进程配置网络出口限制。

### 通过 Redis Session 取得 Web Flag

配置文件还揭示了 PHP Session 使用 Redis 作为存储，并且 Redis 对靶场网络可达。Collect 与 Developers 使用相同的 PHP Session Handler 约定、Redis 数据库和 Session 命名空间。Redis 本身需要 AUTH；密码应从刚刚取得的配置内容中提取，而不是从测试脚本或环境变量中猜测。

先取得 Collect 登录后发放的 PHPSESSID。PHP Redis Session Handler 将会话内容保存在 Redis Key 中；本题中可观察到的会话格式是 PHP 原生 Session 序列化格式。将相应 Session Key 的值改为包含已认证状态的 Session 记录，再把同一个 PHPSESSID 显式重放给开发者门户。操作形式如下，参数中的 Redis 密码来自刚才读取的配置，Session ID 来自 Collect 登录响应：

~~~bash
redis-cli -h <靶机IP> -p 6379 -a '<Redis密码>' \\
  SET "PHPREDIS_SESSION:<PHPSESSID>" 'auth|b:1;'
~~~

然后把 PHPSESSID 带到开发者门户，并使用离线恢复出的 Basic Auth 账户访问。由于开发者门户没有为不同应用隔离 Session 命名空间或验证 Session 来源，它会把这条被改写的记录当成有效登录状态。

注意，这里不是浏览器自动把 host-only Cookie 发送到另一个子域。攻击者需要把取得的 Session ID 主动带到 developers.collect.trytopwn.test。真正的问题是两个应用在 Redis 中共享了可被外部访问的 Session 存储与可互相解释的 Session 数据格式。

进入开发者门户后，集成状态页面会显示 Pollution API 的集成记录，其中包含第一阶段 Web Flag。该 Flag 属于开发者门户的业务数据，而不是从 Flag 文件路径直接读取。

修复应至少包括：Redis 仅允许可信应用网络访问；不同应用使用独立 Redis ACL 用户、数据库或 Key 前缀；Session Cookie 使用明确的 Domain、Path、Secure、HttpOnly 与 SameSite 策略；不同应用不要共享可互相解释的 Session 序列化空间；每个应用都必须独立验证身份与授权状态。仅仅更换 Cookie 名称并不足以替代存储隔离和授权校验。
<!-- TTP-WRITEUP:STAGE:END web-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN user-flag -->
## 第二阶段：应用维护账户 Flag

### PHP Filter Chain 与 www-data 执行

开发者门户在完成 Basic Auth 与应用登录后，会根据 page 参数选择要包含的 PHP 页面。关键实现将用户可控的页面名与 PHP 后缀拼接后传给 include。由于没有使用固定页面映射表，攻击者可以控制 include 的资源路径。

这属于 Local File Inclusion 的真实利用面。PHP Stream Wrapper 与 Filter Chain 可以把一段 PHP 代码经过一系列转换过滤器，最终在 include 过程中还原为可执行内容。Filter Chain 的价值在于构造出符合过滤链语法的资源名，而不是把任意文件路径直接传给 include。

使用 PHP Filter Chain Generator 为以下短 PHP 片段生成 Filter Chain，并将生成的长资源名作为 page 参数提交：

~~~php
<?=shell_exec($_GET[0])?>
~~~

命令参数从数字查询参数 0 传入。通过执行 id 等无副作用命令，确认执行身份为 www-data。随后才能继续分析 www-data 能访问的本地服务和权限边界。

此处的根因是动态 include 直接依赖用户输入。正确修复是把可访问页面映射到固定文件名，拒绝路径分隔符和 Wrapper 语法，并把 include 目标限制在只读页面目录。对 PHP 进程禁用不必要的 URL Wrapper 能缩小攻击面，但不能替代固定路由映射。

### FastCGI Pool 边界：从 www-data 到 victor

单看 PHP-FPM 进程列表，会发现目标存在两个 Pool。默认 www Pool 以 www-data 运行并通过 Unix Socket 接收 Apache 请求；victor Pool 则以 UID/GID 1002 运行，监听目标本机的 127.0.0.1:9000。

FastCGI 是 Web Server 与应用进程之间的二进制请求协议。一个 FastCGI 请求不仅包含脚本路径，还包含 REQUEST_METHOD、SCRIPT_FILENAME、QUERY_STRING、CONTENT_LENGTH 等参数。PHP-FPM 还允许通过 FastCGI 参数传递 PHP_VALUE 配置。若低权限进程能够连接另一个高权限 Pool，并能控制其脚本和 PHP 配置参数，那么这个 Pool 就形成了新的执行身份边界。

从 www-data 的命令执行上下文调用真实的 cgi-fcgi 客户端，向 127.0.0.1:9000 发送 FastCGI 请求。请求设置 SCRIPT_FILENAME、REQUEST_METHOD、QUERY_STRING 等标准 FastCGI 参数，并通过 PHP_VALUE 指定 data:// Base64 内容作为 auto_prepend_file，同时启用该数据流所需的 URL Include 配置。PHP-FPM 会以 victor Pool 的身份先执行该 PHP 片段，再处理指定脚本。通过输出 posix_geteuid() 验证执行 UID 为 1002，并读取 victor 账户持有的第二枚 Flag。

这不是利用一个伪造的 HTTP 接口，也不是把 www-data 直接改名为 victor；它是对真实 FastCGI 监听端口发起协议请求，并由另一个 PHP-FPM Pool 以自己的 Unix 身份执行代码。

修复时应避免让低权限 Web Worker 能连接高权限 FastCGI Pool；高权限 Pool 不应监听可被低权限进程访问的 TCP 回环端口，优先使用权限严格的 Unix Socket；限制可被 FastCGI 客户端控制的 PHP_VALUE 参数；不同 Pool 不应共享可被低权限用户写入的脚本、配置或临时目录。仅把端口绑定到 127.0.0.1 并不能隔离同一主机上的低权限进程。
<!-- TTP-WRITEUP:STAGE:END user-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN root-flag -->
## 第三阶段：系统管理员 Root Flag

### 从 victor 上下文访问内部 API

victor 的 FastCGI 执行上下文既能访问本机数据库，也能连接只监听 127.0.0.1:3000 的 Node.js API。前面通过 XXE 获得的数据库凭据可用于访问内部 pollution_api 数据库。API 的用户表保存角色字段；将刚注册的内部 API 用户提升为 admin 后，再通过正常登录路由取得由服务端签发的 JWT。

这一步体现了服务边界之间的信任传递：外部 Web 应用的配置凭据、数据库权限、FastCGI Pool 身份和内部 API 的角色模型彼此相连。若数据库账号拥有过宽权限，低权限应用进程就可能直接改变内部 API 的授权状态。应为每个应用使用最小权限数据库账户，禁止 Web 应用账号更新不属于其业务职责的角色字段，并让高风险角色变更经过独立的管理流程。

### Node.js 服务端 Prototype Pollution

内部 Express API 的管理员消息接口接收 JSON 请求。处理逻辑先创建普通 JavaScript 对象，再使用 Lodash merge 将用户提供的 JSON 深度合并到该对象，随后调用 child_process.exec 写入消息日志。

Prototype Pollution 的关键不是 JSON 中出现一个名为 __proto__ 的字符串，而是危险的深度合并操作把攻击者控制的属性写入对象原型，使后续代码从原型链继承到本不应由调用者控制的属性。若后续 Gadget 使用普通对象读取这些继承属性，就可能让看似无关的参数影响系统 API 的行为。

Node child_process 的执行选项与环境构造会读取对象属性。被污染的 shell、argv0 和 NODE_OPTIONS 等属性可以改变子进程启动方式。该 Lab 固定使用受影响的 Lodash 4.17.4 作为重建版本，并保留真实的 Node child_process 执行路径。利用 JSON 中的 __proto__ 属性污染默认对象，再让后续 exec 调用继承被污染的执行选项。关键属性包括 shell、argv0 和 NODE_OPTIONS：把 shell 指向 /proc/self/exe，让 argv0 承载 Node JavaScript 代码，再通过 NODE_OPTIONS 的 --require /proc/self/cmdline 让新进程加载该代码，最终使 Node 子进程在容器 Root 身份下运行 JavaScript。

完整验证不是只检查接口返回 200。独立攻击端会从目标内部读取证明文件，确认进程 UID 为 0，并确认输出包含 Root Flag。这样才能证明 Prototype Pollution 已通过真实 Gadget 影响到容器 Root 执行上下文。

修复时应升级到已修复原型污染问题的 Lodash 版本；对不可信 JSON 使用严格 Schema 校验；拒绝 __proto__、prototype 与 constructor 等危险键；避免将不可信对象深度合并进普通对象；对配置对象使用显式字段复制或安全的数据结构。更重要的是，Node API 不应以 Root 身份运行。即使原型污染再次发生，非特权服务身份也能限制影响范围。

本阶段 Root 仅指目标容器内的 UID 0，不代表逃逸容器或获得宿主机权限。
<!-- TTP-WRITEUP:STAGE:END root-flag -->

## 参考资料

- HTB 原题与公开说明：https://www.hackthebox.com/machines/Pollution
- 原题技术研究：https://0xdf.gitlab.io/2023/07/01/htb-pollution.html
- PortSwigger：XXE：https://portswigger.net/web-security/xxe
- PHP：include：https://www.php.net/manual/en/function.include.php
- PHP：Stream Wrappers：https://www.php.net/manual/en/wrappers.php
- PHP-FPM：https://www.php.net/manual/en/install.fpm.php
- Node.js：Child process：https://nodejs.org/docs/latest-v16.x/api/child_process.html
- Lodash 4.17.4：https://github.com/lodash/lodash/tree/4.17.4
- PHP Filter Chain Generator：https://github.com/synacktiv/php_filter_chain_generator
