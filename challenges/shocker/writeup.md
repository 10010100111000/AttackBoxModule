# Shocker 题解

## 从公开服务到普通用户边界

目标是一台初始未提供任何登录凭据的 Linux 主机。服务调查应从实际监听端口开始：HTTP 为 TCP 80，SSH 为 TCP 2222。当前 SSH 服务未开放密码认证，不能因为开放 SSH 就推断能够直接登录。

Apache 首页只有简单的提示文字。后台维护脚本没有首页导航，目录列表亦被禁用。找到实际资源后，可在隔离靶机内用普通请求核对运行时间检查功能：

~~~bash
$ curl -i http://<TARGET_IP>/cgi-bin/user.sh
~~~

正常响应正文以 Just an uptime test script 开始，后面的系统运行时间是动态值。这个功能由 CGI（Common Gateway Interface）提供。与仅返回静态文件不同，CGI 需要启动程序并将请求信息传入进程。RFC 3875 §4.1.18 规定 HTTP Header 可转换为 HTTP_ 元变量，HTTP_USER_AGENT 就是这种请求数据的例子。

当前 CGI 脚本的解释器是官方源码构建、保留漏洞的 GNU Bash 4.3。CVE-2014-6271（Shellshock）涉及 Bash 从环境变量导入函数定义时没有正确隔离函数定义与其后续内容。正常情况下请求头应当仅是数据；在这个旧解释器的特定启动路径中，数据可能影响实际执行。这与应用主动拼接 shell 命令的普通命令注入在根因上有所不同。

观察该边界时不能只看到 HTTP 200 就认为获得了执行权限，还需要核对系统执行身份。历史验收确认实际执行用户为 shelly、UID 为 1001。在当前训练目标中，普通用户验证文件位于 /home/shelly/user.txt。提交其中的 User Flag，不能把账户名当成 Flag。

## 从普通用户到管理权限边界

在同一个 Challenge 中取得普通用户立足点后，可以检查实际授权：

~~~bash
$ id
$ sudo -l
~~~

sudoers 规则允许 shelly 以 root 身份免密运行 /usr/bin/perl，未限定命令行参数。这里的风险不是 Perl 自身存在某个内存破坏漏洞，而是管理员把可执行任意程序逻辑的解释器当成了受限管理工具。根据 sudoers(5)，未指定参数约束意味着调用者可以选择参数；NOPASSWD 只控制认证要求，不是权限隔离机制。

本题通过验证普通身份与 root 文件访问权限的差异来检查这个配置问题。历史隔离网络测试已确认最终目标 /root/root.txt 可在授权的 root 执行上下文中读取。提交其中的完整 Root Flag，完成两个阶段。

## 修复与复盘

这两个问题需要分别修复：升级 Bash、关闭不必要的 CGI，避免请求数据跨越解释器的执行边界；同时撤销通用解释器的宽泛 sudo 授权，改用固定、受保护且执行最少必要操作的管理程序。即使修复其中一个问题，另一个权限缺陷也不应被保留。

参考：[RFC 3875 §4.1.18](https://datatracker.ietf.org/doc/html/rfc3875#section-4.1.18)、[NVD CVE-2014-6271](https://nvd.nist.gov/vuln/detail/CVE-2014-6271)、[sudoers(5)](https://man7.org/linux/man-pages/man5/sudoers.5.html)。
