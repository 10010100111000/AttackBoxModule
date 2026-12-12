# Uptime Monitor 题解

本题考察 Web 服务器调用外部程序时，请求数据如何经过 CGI 接口进入解释器，以及这一执行边界与系统用户身份的关系。

## 调查公开服务

从刚启动的靶机开始。在沙箱中将 `TARGET_IP` 设置为当前实例分配的私网地址，再访问公开网站。下列命令中的变量指向本题实例，不要使用其他机器的地址。

~~~bash
$ curl -i "http://$TARGET_IP/"
~~~

当前 HTTP 服务监听 TCP 80，首页的可见文字为：

~~~text
Don't Bug Me!
~~~

页面没有维护功能的导航。SSH 在 TCP 2222 上监听，但本题并未提供登录凭据，且目标禁用了 SSH 密码认证。因此，开放 SSH 端口不等于取得登录权限。

Web 服务器的目录权限与文件访问权限是两件不同的事。禁止目录列表并不意味着已经禁止访问其中每个资源。通过资源调查识别维护脚本之后，使用正常 GET 请求检查其响应：

~~~bash
$ curl -i "http://$TARGET_IP/cgi-bin/user.sh"
~~~

正常行为是返回 HTTP 200，响应正文的固定开头如下：

~~~text
Just an uptime test script
~~~

随后是动态的系统运行时间和负载信息。上面只列出固定文本，不将某次运行的时间、负载或 HTTP Date 当作标准答案。脚本文件名是 `user.sh`，这是资源发现问题要求确认的事实。

## CGI 的正常机制

CGI（Common Gateway Interface，通用网关接口）定义了服务器与外部程序之间交换请求和响应的方式。处理请求时，Web 服务器选择外部程序，将请求相关信息作为元变量（Meta-variable）传递，并收集程序生成的响应。CGI 不是一种编程语言。

RFC 3875 §4.1.18 描述了 HTTP 请求头与 CGI 元变量的映射规则：字段名转为大写，将连字符替换为下划线，再添加 HTTP_ 前缀。例如普通 User-Agent 字段对应 HTTP_USER_AGENT。并不是所有头部都必然被传入每个 CGI 实现，具体行为受服务器配置和协议约束影响。

当前维护程序通过 Apache 原生 mod_cgi 执行，脚本逻辑本身非常简单：声明纯文本响应，输出说明文字并调用 uptime。它没有将客户端请求体作为业务命令处理。

## Shellshock 的根因

GNU Bash 支持向子 Bash 进程导出函数定义。在自己的沙箱终端中，可以用一个普通函数理解这一机制；以下示例只在本地调用固定函数，不向目标发送请求：

~~~bash
$ demo() { printf '%s\n' 'function imported'; }
$ export -f demo
$ bash -c demo
function imported
~~~

普通变量和函数定义有不同的语义。正常的函数导入应该只恢复定义，而不在解析阶段执行额外的程序逻辑。CVE-2014-6271（Shellshock）破坏的正是这项边界：旧版 Bash 会错误地处理函数定义之后的内容。

当前目标为专门隔离的 GNU Bash 4.3 未修补版本。单凭 Apache 响应头不能判定 CGI 所使用的 Bash 版本，也不能证明存在 Shellshock；必须区分 Web 服务器指纹、具体脚本的解释器以及实际执行行为。这个漏洞并不是 uptime 命令的缺陷，也不是所有 CGI 程序都会受到影响。

## 确认身份与提交目标

判断 Web 执行边界时，需要以实际系统身份为证据，而不能仅根据页面文字或 HTTP 200 判断。

在已取得的目标普通用户执行上下文中，使用身份检查命令：

~~~bash
$ id
~~~

本题应确认的固定身份字段为 `uid=1001(shelly)`；其他组信息以实例实际输出为准。注意，CGI 命令执行与交互式登录 Shell 不完全相同，不能因为一次 HTTP 响应包含命令输出就认为已经建立了 SSH 会话。

当前 User Flag 位于 `/home/shelly/user.txt`。确认普通账户的访问边界后，提交文件中的完整 Flag。本题到此结束，不需要取得 root 身份。

## 防御

修复应覆盖受支持的 Bash 更新、无用 CGI 接口的移除、请求数据与解释器的隔离，以及 Web 服务账户的最小权限。Shellshock 后续补丁涉及多个相关缺陷，不应只根据版本字符串或单个 CVE 的修复状态判断服务已经安全。

参考资料：[RFC 3875 §4.1.18](https://datatracker.ietf.org/doc/html/rfc3875#section-4.1.18)、[Red Hat：CVE-2014-6271](https://access.redhat.com/security/cve/cve-2014-6271)。
