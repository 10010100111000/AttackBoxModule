# Horizontall — 完整题解（内部草稿）

> **内部验收状态：尚未达到正式题解发布条件。** 目前已验证组件版本、ORM 根因、SSH/本机转发、Laravel 调试信息及 Ignition 的无害文件写入；但 Strapi 正向 HTTP 密码重置、插件安装到真实 `strapi` Shell、Ignition PHAR 反序列化到 Root Flag 三个玩家侧阶段仍未完成端到端验收。本稿只记录已证实事实和待补证据，不得作为完成版题解生成或发布。

<!-- TTP-WRITEUP:COMMON:BEGIN -->
## 环境与目标

Horizontall 是一台 Linux 主机，公开提供 HTTP 与 SSH 服务。公开站点使用 Vue 前端；后台 API 由 Strapi 提供。主机内部还运行一个只监听回环地址的 Laravel 应用。

本 Lab 由两个连续的 Flag 阶段组成，并由同一个容器实例承载：

1. Strapi 服务账户阶段：目标是验证 Web 管理功能的身份边界，并取得 User Flag。
2. Laravel 本机服务阶段：在已有服务账户访问的前提下，检查内部 Web 服务和主机权限边界，并取得 Root Flag。

公开站点和 API 使用不同虚拟主机。测试或本地访问时，应按靶场提供的域名映射访问，不要把内部 API 地址误当作独立公网服务。Strapi、MariaDB 与 Laravel 分别监听回环地址；Laravel 不应直接暴露到公网。

**环境重建说明：** Strapi 版本固定为 `3.0.0-beta.17.4`，运行时 Node.js 为 `12.22.5`；Laravel 为 `8.43.0`，PHP 为 `7.4.22`，Ignition 为 `2.5.1`。重建环境使用 Debian 11 与 MariaDB 10.5，分别替代原始环境的 Ubuntu 18.04 与 MySQL 5.7.35。这些差异属于明确的打包替代，不应描述成原机版本。

<!-- TTP-WRITEUP:COMMON:END -->

<!-- TTP-WRITEUP:STAGE:BEGIN user-flag -->
## 第一阶段：Strapi 服务账户与 User Flag

> **阶段状态：未完成玩家侧 E2E。** 下列内容是已验证的组件行为与待验收路径，不代表已经通过真实 HTTP 利用取得了 Flag。

### 已确认的环境与组件

- 管理初始化接口报告 Strapi `3.0.0-beta.17.4`。
- Strapi 使用真实 Bookshelf 0.15.2 适配器和 SQL 后端。
- 管理员由 Lab 初始化过程创建，没有预置可预测的密码重置令牌。
- User Flag 文件路径为 `/home/developer/user.txt`，权限为 `0444`，所有者为 `developer`。CI 已确认 `strapi` 账户可读取该文件；这只是文件权限验证，不等同于玩家已经通过漏洞链取得该文件。
- SSH 服务允许 `strapi` 账户使用公钥认证，以便后续访问内部服务。

### 漏洞根因分析

CVE-2019-18818 涉及 Strapi 管理员密码重置流程对调用者提供的令牌值缺乏严格类型约束。该版本的管理控制器将请求中的 code 值传入 Bookshelf 查询。Bookshelf 0.15.2 的 `Sync.first()` 会在构造 SQL 查询条件前移除普通对象属性；当查询条件中的令牌值为普通对象时，该属性可能被忽略，查询条件因此不再按预期约束重置令牌。

CI 已直接调用安装版本的 Bookshelf `Sync.first()`，确认普通对象条件会被移除，而字符串条件会保留为查询条件。这证明了 ORM 层的根因行为，但还没有证明 Strapi HTTP 控制器会按预期完成管理员密码重置，也没有证明新密码能够成功登录。

CVE-2019-19609 涉及 Strapi 管理员插件安装流程对插件名称校验不足。当前构建保留了上游 Strapi 控制器与 CLI 实现，并通过源码指纹检查确认相关实现存在。源码指纹只能证明目标组件包含相关代码，不能证明经过真实管理请求后可以获得 `strapi` 进程的交互式访问。

### 尚待完成的玩家侧验收

- 通过真实 Strapi HTTP 管理员密码重置路由验证身份状态变化，并验证新密码登录。
- 在管理员身份下验证插件安装路径的真实行为，并确认执行上下文确实是 `strapi` 服务账户。
- 通过该玩家侧立足点读取 User Flag，并与版本化 Flag Manifest 对照。
- 将以上过程的实际请求、响应、会话状态和 Flag 读取结果作为阶段证据。

在上述项目完成前，不得将管理员密码重置、插件安装命令执行或 User Flag 获取描述为已经成功。

### 防护与修复建议

- 对密码重置令牌实施严格类型、格式和长度验证；不要把未经验证的对象直接交给 ORM。
- 对插件名称使用严格 allowlist，避免不可信输入进入 CLI 或包管理器执行上下文。
- 管理员接口应要求强认证，限制敏感操作的来源，并及时升级到修复版本。
<!-- TTP-WRITEUP:STAGE:END user-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN root-flag -->
## 第二阶段：Laravel 本机服务与 Root Flag

> **阶段状态：未完成 PHAR 反序列化 E2E。** SSH 转发、Laravel 调试信息和 Ignition 无害文件写入已通过工程验收；尚未证明玩家能够通过真实 PHAR 反序列化取得 Root Flag。

### 已确认的前置条件与内部服务

- Laravel 监听 `127.0.0.1:8000`，不是公开网络监听服务。
- SSH 本地端口转发已在 CI 中验证，可从攻击机侧访问该回环服务。
- `/profiles` 页面会触发 Laravel 调试错误，并显示应用目录与 Profile 视图路径。
- Laravel 运行版本为 `8.43.0`，PHP 为 `7.4.22`，`APP_DEBUG=true`。
- 目标包含真实 `facade/ignition 2.5.1`，并固定 Monolog 2.7.0；CI 已确认对应的 Monolog 类和 PHP PHAR Stream Wrapper 存在。
- Root Flag 文件路径为 `/root/root.txt`，权限为 `0400`、所有者为 root。CI 的容器内部检查只能证明文件和权限设置正确，不能替代玩家侧 Root Flag 获取证据。

### 已验证的 Ignition 行为

CI 已确认 Ignition 健康检查和 Solution 路由可用，并通过 `MakeViewVariableOptionalSolution` 对 Laravel 存储目录中的一次性 Blade fixture 执行了正常文件写入。这验证了无害的 Solution 文件操作路径。

该测试没有创建或触发 PHAR 文件，也没有执行反序列化。因此不能把它写成 CVE-2021-3129 的利用成功证明。

### 漏洞根因与修复建议

CVE-2021-3129 与旧版 Ignition 的调试解决方案文件操作和 PHP Stream Wrapper 使用方式有关。若调试接口对外可达，且攻击者能够控制相关文件操作路径，则可能与 PHAR Stream Wrapper 的反序列化行为组合，形成高权限代码执行风险。

修复应关闭生产环境的 `APP_DEBUG`，升级到修复版本的 Ignition，限制调试解决方案接口访问，并避免以 root 身份运行 Web 应用。调试文件操作应限制在专用、低权限且不可被外部控制的目录中。

### 尚待完成的玩家侧验收

- 从已验证的 Strapi SSH 立足点建立本地转发，并通过玩家视角访问 Laravel 调试页面。
- 验证目标日志与文件处理行为在真实服务中的表现。
- 使用目标真实组件验证 PHAR 反序列化路径。
- 通过玩家可访问的服务端响应或已建立的 Shell 读取 Root Flag，并与版本化 Flag Manifest 对照。

在以上步骤完成前，不得将 PHAR 反序列化或 Root Flag 获取描述为已经成功。
<!-- TTP-WRITEUP:STAGE:END root-flag -->
