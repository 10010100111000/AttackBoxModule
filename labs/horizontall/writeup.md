# Horizontall — 完整题解

## 环境与目标

靶机对外提供 HTTP 和 SSH。公开站点由静态前端构成，后台由 Strapi 提供；主机内部还运行一个只监听回环地址的 Laravel 应用。

本题分为两个连续阶段：

1. 利用 Strapi 管理功能中的真实漏洞取得 `strapi` 服务账户权限，读取 User Flag。
2. 通过 SSH 本地端口转发访问 Laravel 调试服务，利用真实 Ignition 漏洞取得 Root 权限。

两个阶段共用同一台容器。

## 第一阶段：Strapi 服务账户

首先检查公开页面及其 JavaScript 资源，识别后台 API 虚拟主机。查看管理初始化信息，确认 Strapi 版本为 `3.0.0-beta.17.4`。

该版本的密码重置问题来自真实的 Strapi 管理员控制器与 Bookshelf ORM 之间的类型处理差异。控制器把请求中的 code 直接交给 Bookshelf；Bookshelf 0.15.x 的 Sync.first() 会从查询条件中移除普通对象属性，导致重置令牌条件被丢弃，查询退化为取第一条管理员记录。该行为在本题使用的 SQL 后端上同样成立，并不依赖 MongoDB。

该版本存在两个相互衔接的安全问题：

- CVE-2019-18818：管理员密码重置时，令牌查询未正确约束调用者提供的数据类型。
- CVE-2019-19609：插件安装控制器未对插件名称进行充分校验，导致输入进入 CLI 执行上下文。

利用真实管理员重置与插件安装路由取得 Strapi 服务账户的执行权限。这里必须使用上游 Strapi 控制器和真实组件，不允许用自定义模拟 API 代替。

取得 Shell 后确认当前用户为 `strapi`，并检查开发者主目录。User Flag 位于：

`/home/developer/user.txt`

该文件由 `developer` 所有，权限为 `0444`，因此 Strapi 服务账户可以读取。

## 第二阶段：本机 Laravel 服务

数据库配置中的 `developer:#J!:F9Zt2u` 是数据库账户凭据，不是 Linux Developer 的 SSH 登录密码。

在 Strapi 用户目录中添加自己的 SSH 公钥，然后通过 SSH 建立本地端口转发，将靶机的 `127.0.0.1:8000` 映射到攻击机本地端口。

访问 Laravel 的 `/profiles` 页面。调试错误会显示：

- Laravel 应用路径：`/home/developer/myproject`
- Profile 模板路径：`resources/views/profile/index.blade.php`
- Laravel 日志目录：`storage/logs`

目标运行 Laravel 8.43.0、PHP 7.4.22 和 Ignition 2.5.1，且调试模式开启。该组合保留 CVE-2021-3129 所需的真实 Ignition 文件操作与 PHAR 反序列化路径。

完成 Root 阶段后，Flag 位于：

`/root/root.txt`

文件由 root 所有，权限为 `0400`。

## 漏洞根因与修复建议

### Strapi

- 对密码重置令牌进行严格类型和格式验证，不允许将调用者控制的对象直接传入 ORM 查询。
- 对插件名称实施严格 allowlist 校验，避免不可信输入进入 npm 脚本执行上下文。
- 管理接口使用强认证，并及时升级到修复版本。

### Laravel

- 生产环境关闭 `APP_DEBUG`。
- Laravel 服务使用非特权账户运行。
- 升级 Ignition 至修复版本。
- 限制调试解决方案接口的可访问范围，并避免对不可信输入使用可写 PHP Stream Wrapper。
