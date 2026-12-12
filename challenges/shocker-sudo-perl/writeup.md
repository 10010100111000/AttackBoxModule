# Maintenance Audit 题解

从新启动的靶机开始调查公开服务，在本题中建立普通用户执行上下文，再审查系统管理权限。最终目标仅为 Root Flag；初始不提供登录凭据或执行会话。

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

## 阅读 sudo 授权

本节承接前面的 CGI 身份验证，使用本题同一目标的普通用户执行上下文。无需完成任何其他 Challenge，也不要求预先建立交互式 Shell。

用于检查授权的诊断命令为：

~~~bash
$ sudo -n -l
~~~

`-l` 列出当前主体的授权；`-n` 禁止交互式密码询问，适合没有交互终端的执行环境。如果需要密码，该命令可能失败。该命令本身并不表示已经获得 root 权限。

当前靶机的实际策略为：

~~~text
shelly ALL=(root) NOPASSWD: /usr/bin/perl
~~~

这是当前靶机的 sudoers 配置规则；终端授权列表的排版可能有所不同。需要理解以下字段：

- `shelly`：被委派权限的用户。
- `ALL`：授权适用的主机列表。
- `(root)`：允许的 RunAs 目标用户。
- `NOPASSWD`：此项授权不需要再次输入密码。
- `/usr/bin/perl`：允许执行的程序路径，规则没有设置参数限制。

依据 sudoers(5)，只指定程序路径而没有附加参数匹配条件，与明确约束参数的授权不同。程序本身的功能也必须纳入权限评估。

## 分析权限设计

管理员想委派固定维护工作时，授权应该限制在实际需要的任务上。通用解释器却可以执行不同的程序逻辑。当前策略把解释器的执行权整体委派给普通账户，且其目标身份是 root，因此不能将这条规则理解为只允许一项特定维护功能。

`NOPASSWD` 主要影响认证流程，不等于命令能力或资源访问限制。即便删除这个标签，也无法修复已经授权的通用解释器能力过大的根本问题。应同时审查被授权程序的功能、参数、配置文件、文件所有权及执行身份。

## Root Flag 与权限边界

前面的 sudo 授权列出了可在 root 身份下运行的 Perl 解释器，且未约束其参数。这里应依据该解释器的实际文件访问能力验证管理权限边界，而不是只凭授权列表判定已经完成提权。

目标文件 /root/root.txt 的所有者为 root，权限为 0600。确认授权上下文实际能够访问该受保护文件后，提交当前实例返回的完整 Root Flag。普通账户的 User Flag 不能替代这一目标；容器内 root 也不代表宿主机 root。

本题只要求 Root Flag，不要求提交 User Flag。

## 防御

撤销对通用解释器的宽泛授权；确需委派时，采用管理员拥有、普通用户不可改写的固定功能程序，限制其输入和所需资源，并通过审计验证实际授权效果。与此同时更新 Bash，移除不必要的 CGI 服务，避免初始 Web 执行缺陷重新暴露系统账户。

参考资料：[sudoers(5)](https://man7.org/linux/man-pages/man5/sudoers.5.html)、[RFC 3875 §4.1.18](https://datatracker.ietf.org/doc/html/rfc3875#section-4.1.18)、[Red Hat：CVE-2014-6271](https://access.redhat.com/security/cve/cve-2014-6271)。

## 公开操作参考

[Shocker Walkthrough（D23R）](https://dua2z3rr.github.io/posts/Shocker-Walkthrough/)；[Shocker Walkthrough（Hackethical）](https://writeups.hackethical.be/writeups/shocker/)。

从服务枚举和 CGI 初始访问部分开始阅读，再参考 sudo 授权与 Root 验证部分；无需提交 User Flag。 参考资料中的具体地址、系统版本、UID、解释器路径和 Flag 以本平台当前实例为准，不直接套用原环境的输出。
