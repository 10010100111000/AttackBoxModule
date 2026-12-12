# Uptime Monitor 题解

从新启动的靶机开始，调查公开服务、维护脚本及 CGI 解释器的执行边界，验证普通系统用户的访问权限。目标为 User Flag，不包含本地提权考核。

## 从初始靶机开始

启动本题靶机，在沙箱终端输入当前实例分配的私网 IP。以下所有针对目标的操作仅用于这台由平台分配的隔离训练实例。

~~~bash
$ read -r -p 'Target IP: ' TARGET_IP
$ nmap -sV -p- "$TARGET_IP"
~~~

需要识别的服务是 TCP 80 上的 HTTP，以及 TCP 2222 上的 OpenSSH。扫描结果中的版本、响应时间等细节以本次实际运行结果为准。目标未提供 SSH 登录凭据，SSH 密码认证也被关闭，因此先调查公开 Web 服务。

~~~bash
$ curl -i "http://$TARGET_IP/"
~~~

首页包含以下可见文字：

~~~text
Don't Bug Me!
~~~

首页没有维护功能的导航。需要继续调查未链接的 Web 资源，而不是将首页视为整个应用的全部功能。可以利用本地已有的 Web 资源字典进行目录及脚本扩展名枚举；先寻找存在的 CGI 目录，再在该目录内寻找 shell 脚本。目录存在但禁止列出文件，不代表其中的资源都不可访问。

发现候选 CGI 目录后，用普通请求确认目录响应及具体资源。当前靶机的运行时间检查脚本为：

~~~bash
$ curl -i "http://$TARGET_IP/cgi-bin/user.sh"
~~~

正常响应为 HTTP 200，正文固定开头如下：

~~~text
Just an uptime test script
~~~

其后是动态的系统运行时间和负载信息。上述固定文本与当前靶机脚本一致。此时可以确认脚本文件名为 user.sh。还没有获得系统用户的执行上下文。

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

## 验证 CGI 执行边界与用户身份

公开题解所展示的 Shellshock 原理与本题一致：请求头被转换成 CGI 环境变量，旧版 Bash 在导入函数定义时错误处理定义后的内容。不过当前镜像采用独立构建的 Bash 4.3 和 Alpine，不能直接沿用其他环境中的 Bash 路径、反向连接方式或终端输出。

在本题的隔离实例上，先以普通请求确认业务行为，然后根据 CVE-2014-6271 的原理检查解释器是否接受超出函数定义边界的内容。验证只需要获得目标程序的实际执行身份，不要求建立交互式 Shell。

目标成功响应应包含以下身份字段：

~~~text
uid=1001(shelly)
~~~

这项身份必须来自目标 HTTP 响应，而不是在攻击沙箱本机运行 id 所得到的结果。若收到 HTTP 500，先区分 CGI 响应格式错误与解释器行为，不要直接把服务错误判断成漏洞成立。CGI 响应包含首部与正文的分隔；正常 uptime 文本也可能跟随验证结果出现。

## User Flag

确认目标进程的执行身份为 shelly 后，当前 Challenge 的验证文件是 /home/shelly/user.txt。沿用前面确认的目标执行上下文读取该文件；提交实际返回的完整 Flag。

读取文件与确认账户身份属于同一普通用户权限边界，不需要再次取得 SSH 登录权限，也不需要完成任何其他 Challenge。

本题至此结束，不涉及本地提权。

## 防御

修复应覆盖受支持的 Bash 更新、无用 CGI 接口的移除、请求数据与解释器的隔离，以及 Web 服务账户的最小权限。Shellshock 后续补丁涉及多个相关缺陷，不应只根据版本字符串或单个 CVE 的修复状态判断服务已经安全。

参考资料：[RFC 3875 §4.1.18](https://datatracker.ietf.org/doc/html/rfc3875#section-4.1.18)、[Red Hat：CVE-2014-6271](https://access.redhat.com/security/cve/cve-2014-6271)。

## 公开操作参考

[Shocker Walkthrough（D23R）](https://dua2z3rr.github.io/posts/Shocker-Walkthrough/)；[Shocker Walkthrough（Hackethical）](https://writeups.hackethical.be/writeups/shocker/)。

阅读公开题解的服务枚举、CGI 发现与普通用户阶段即可；本题不要求继续阅读提权部分。 参考资料中的具体地址、系统版本、UID、解释器路径和 Flag 以本平台当前实例为准，不直接套用原环境的输出。
