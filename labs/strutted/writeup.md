# Strutted — 完整题解

<!-- TTP-WRITEUP:COMMON:BEGIN -->
## 环境与目标

Strutted 是一套图片托管服务。访客可以上传 JPEG、PNG 或 GIF，应用会把图片写入上传目录，并在 SQLite 中保存短链接与图片路径的映射。公开入口由 Nginx 提供，后端是运行在 Tomcat 9 上的 Java Web 应用。

本 Lab 使用一台 Ubuntu 22.04 容器，HTTP 80 由 Nginx 反向代理至仅监听 loopback 的 Tomcat 8080，SSH 22 由 OpenSSH 提供。应用使用 Java 17、Apache Struts 6.3.0.1 和 SQLite。不要把 Tomcat 8080 或数据库端口映射到宿主机。

将 strutted.trytopwn.test 解析到靶机 IP 后访问站点。正常上传流程是浏览器向 upload.action 发送 multipart/form-data；Struts Filter 将请求交给 Upload Action，Action 校验 MIME 类型和图片 magic bytes，创建带时间戳的目录，保存文件，再将短 ID 与图片路径写入 URL_MAPPING 表。

这台机器有三个独立 Flag 阶段：
- Web 服务账户：Tomcat 进程的权限边界，Flag 存放在应用 SQLite 数据库的 APP_CONFIG 表。
- 普通用户：james 的 SSH 身份，Flag 位于其 home 目录。
- Root：系统管理员权限，Flag 位于 /root。

原题 HTB 的主要目标是 User 与 Root。Web Flag 是 TryToPwn 增加的教学阶段，用于让 Web 服务账户 foothold 本身成为可独立考核的目标。三枚 Flag 均由版本 1.0.0 Manifest 固定，容器启动不会重新生成。

## 相关版本与参考资料

Apache Struts 6.3.0.1 属于 CVE-2024-53677 受影响版本范围。应用使用旧的 FileUploadInterceptor，而不是修复版本要求的新 ActionFileUploadInterceptor。该漏洞不能仅凭依赖版本推断；本 Lab 的 CI 通过真实上传请求将 JSP 写入 Web 应用目录，并验证 JSP 以 tomcat 身份执行。

- Apache Struts 安全公告 S2-067： https://cwiki.apache.org/confluence/display/WW/S2-067
- NVD CVE-2024-53677： https://nvd.nist.gov/vuln/detail/CVE-2024-53677
- Apache Struts 6.3.0.1： https://central.sonatype.com/artifact/org.apache.struts/struts2-core/6.3.0.1
- tcpdump 手册： https://man7.org/linux/man-pages/man8/tcpdump.8.html
- HTB 原题与公开复盘： https://www.hackthebox.com/machines/strutted · https://0xdf.gitlab.io/2025/01/28/htb-strutted.html
<!-- TTP-WRITEUP:COMMON:END -->

<!-- TTP-WRITEUP:STAGE:BEGIN web-flag -->
## 第一阶段：Web 服务账户 Flag

### 目标与前置条件

从公开图片托管服务开始。目标不是单纯找到一个上传接口，而是确认服务端如何处理上传文件名、如何选择保存路径，以及 Web 应用进程实际拥有什么权限。完成后应能证明服务器端代码以 Tomcat 服务账户执行，并从应用数据库取得 Web Flag。

### 侦察、发现与判断

先正常访问首页，检查上传表单的 multipart 请求。提交一张普通图片后，可以观察到应用生成短分享链接，并通过 /s/短 ID 显示图片。How、About 页面说明了正常业务流程；/download.action 提供项目构建包，可用于检查应用依赖与 Struts 配置。

下载项目包并检查 Maven POM，可见 struts2-core 版本为 6.3.0.1。Struts 配置为 upload Action 显式引用 fileUpload 拦截器。应用的 Upload Action 暴露 upload、uploadFileName 和 uploadContentType 属性，并在保存时使用客户端绑定的文件名构造目标文件：

    File destination = new File(timeDirectory, uploadFileName);
    FileUtils.copyFile(upload, destination);

正常情况下，上传文件名只应是一个文件名，不应决定服务器端目录结构。这里的关键问题是：旧版 Struts 文件上传参数绑定允许请求中的 top.UploadFileName 参数影响 Action 的上传文件名属性。由于 Action 又把这个值直接交给 File 构造函数，文件名中的相对路径片段能够改变最终保存位置。

Apache 的 S2-067 公告说明，受影响版本在使用旧 FileUploadInterceptor 时存在文件上传路径遍历问题。升级到修复版本并迁移到新的 ActionFileUploadInterceptor 是必要条件；仅在业务代码里检查扩展名并不能修复 Struts 的参数绑定缺陷。

### 利用过程与 Flag 验证

正常图片校验同时检查 Content-Type 和图片文件头。验证时可使用带 JPEG magic bytes 的测试文件，并在文件内容中放置 JSP 页面。请求中需要区分真正的上传文件字段与覆盖文件名的参数：

    Content-Disposition: form-data; name="Upload"; filename="probe.jpg"
    Content-Type: image/jpeg

    <JPEG magic bytes followed by JSP content>

    Content-Disposition: form-data; name="top.UploadFileName"

    ../../probe.jsp

上传 Action 先在 ROOT/uploads/时间戳 下创建目录。文件名中的两个上级目录片段使最终目标落到 ROOT Web 应用目录下，而不是预期的 uploads 子目录。随后通过 HTTP 请求访问新写入的 JSP。页面返回当前 Java 进程身份，结果为 tomcat，证明请求已从文件上传问题推进到服务器端代码执行。

本 Lab 的 CI 使用无害 JSP 探针执行了这条真实路径，验证 JSP 实际以 tomcat 身份运行，并由该 JSP 直接通过 JDBC 查询真实 SQLite 数据库，返回与 Manifest 一致的 Web Flag。取得该身份后，也可以检查应用运行时数据目录。Web Flag 存在 SQLite 数据库 /var/lib/strutted/data/url_mappings.db 的 APP_CONFIG 表，键名为 web_flag：

    sqlite3 /var/lib/strutted/data/url_mappings.db "SELECT CONFIG_VALUE FROM APP_CONFIG WHERE CONFIG_KEY = 'web_flag';"

数据库目录为 tomcat:tomcat 0750，数据库文件为 tomcat:tomcat 0640。Tomcat 能读取数据库，james 无法遍历数据库目录。Web Flag 由构建阶段的受保护 seed 在应用首次初始化时写入数据库，随后删除 seed 文件；容器重启不会重新生成或轮换 Flag。CI 验证数据库实际值与版本 Manifest、Challenge 答案一致。

### 原理与漏洞根因

Struts 的文件上传拦截器负责解析 multipart 请求并把上传文件元数据绑定到 Action 属性。旧机制对上传文件名属性的参数绑定处理存在缺陷，允许攻击者控制本应由框架管理的文件名信息。应用再把这个值当作可信的相对路径使用，导致两层问题叠加：框架层参数绑定可被利用，业务层又没有把文件名限制为单一 basename。

Java 的 File(parent, child) 并不会自动保证 child 始终位于 parent 目录内。若 child 包含 .. 路径片段，规范化后的目标路径就可能逃离上传目录。因为目标位于 Tomcat 的 Web 应用根目录，Tomcat 会把写入的 JSP 当作应用页面解析，而不是作为普通图片静态文件返回。

取得 Web Flag 还需要区分进程身份与文件权限。JSP 代码执行的身份是 tomcat；应用数据库目录允许 tomcat 访问，但不允许 james 访问。因此 Web Flag 证明的是应用服务账户边界被突破，不等同于取得 SSH 用户或 root 权限。

### 防护、修复与边界

将 Apache Struts 升级到包含 S2-067 修复的版本，并迁移到 ActionFileUploadInterceptor。业务代码还应忽略客户端提供的存储文件名，使用服务器生成的随机 ID 作为实际文件名；对目标路径执行规范化并确认它仍位于预期上传目录之下。上传文件应存放在 Web 根目录之外，并由独立静态文件处理器提供下载，不能让上传目录中的 JSP 或其他服务器端脚本被执行。
<!-- TTP-WRITEUP:STAGE:END web-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN user-flag -->
## 第二阶段：James User Flag

### 目标与前置条件

本阶段从已经取得的 Tomcat 服务端执行能力开始。目标是确认应用配置中是否存在可跨服务复用的凭据，并验证这些凭据能否建立真正的 SSH 会话。Tomcat 身份本身不能读取 james 的 User Flag。

### 侦察、发现与判断

枚举 Tomcat 的运行配置。当前部署使用 Ubuntu Tomcat 9 的配置目录，tomcat-users.xml 位于 /etc/tomcat9/tomcat-users.xml。该文件由 root:tomcat 持有，权限为 0640，因此 Tomcat 服务账户可以读取。

配置文件保留了一个注释掉的示例管理员账户及其密码。虽然这个示例账户没有启用 Tomcat Manager 登录，但口令被错误地复用为本机 james 账户的 SSH 密码。这里真正需要验证的不是配置文件中是否出现一段密码，而是该密码是否在另一个身份边界上仍然有效。

### 利用过程与 Flag 验证

从 Tomcat 进程上下文读取配置后，使用发现的口令通过 OpenSSH 登录 james：

    ssh james@strutted.trytopwn.test

登录成功后确认当前身份，并读取该用户权限范围内的 Flag：

    id
    cat /home/james/user.txt

CI 使用真实 SSH 客户端执行密码认证，确认服务端接受 james 登录，并返回与 Manifest 完全一致的 User Flag。容器权限测试同时确认 Tomcat 无法读取 /home/james/user.txt，而 james 可以读取自己的 Flag。

### 原理与漏洞根因

Web 服务账户与 Linux 用户账户是不同的安全主体。Tomcat 为读取应用配置而拥有该文件的访问权限，本身并不意味着它应该掌握一个可登录系统账户的口令。将应用配置凭据复用为 SSH 密码，把原本局限于 Web 服务进程的配置读取问题扩展成了交互式 Linux 登录。

这不是 SSH 协议漏洞，也不是通过 Web RCE 自动获得了 james 的 UID。真正跨越边界的是凭据复用：先以 tomcat 身份读取配置，再使用同一口令通过 OpenSSH 完成独立认证。CI 分别验证了配置文件权限与 SSH 登录，但没有把从 JSP 读取口令到 SSH 登录包装成一条连续的玩家侧 E2E。

### 防护、修复与边界

不要在生产配置中保留可复用的示例密码。应用服务凭据、Tomcat 管理凭据和 Linux 用户口令应分别生成、存储和轮换。若 Web 应用只需要读取某个服务配置，应使用专门的低权限凭据，不应让配置泄露直接转换为 SSH 登录能力。对 Tomcat 配置文件采用最小权限只能降低暴露面，无法抵消 Web RCE 发生后同一进程已经拥有的读取权限。
<!-- TTP-WRITEUP:STAGE:END user-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN root-flag -->
## 第三阶段：Root Flag

### 目标与前置条件

本阶段从已验证的 james SSH 身份开始。User Flag 已经取得；现在需要审计 james 被允许执行的系统管理操作，判断这些操作是否真的被限制在安全范围内。

### 侦察、发现与判断

检查 sudo 规则：

    sudo -l

james 可以免密码执行 /usr/sbin/tcpdump。tcpdump 是合法的抓包工具，但允许用户完全控制其命令行参数，与只允许用户查看固定网络接口并不相同。尤其需要关注抓包文件轮转后的处理参数。

### 利用过程与 Flag 验证

tcpdump 的几个选项共同形成了执行边界：

- -G 1：按时间间隔轮转抓包文件。
- -W 1：限制轮转文件数量；达到上限后停止。
- -z：每次抓包文件轮转后执行指定的 post-rotate helper。
- -Z root：指定 tcpdump 在打开抓包设备或文件后使用的身份；在本规则允许的调用方式下，helper 保持 root 权限执行。

在 james 的 home 目录创建一个普通 shell helper：

```bash
cat > /home/james/root-helper.sh <<'SH'
#!/bin/sh
cat /root/root.txt > /home/james/root.txt
chown james:james /home/james/root.txt
chmod 0600 /home/james/root.txt
SH
chmod 0755 /home/james/root-helper.sh
```

然后允许 tcpdump 完成一次轮转：

```bash
sudo /usr/sbin/tcpdump -ln -i lo -w /dev/null -W 1 -G 1 -z /home/james/root-helper.sh -Z root &
TCPDUMP_PID=$!
sleep 1
curl -fsS http://127.0.0.1/ >/dev/null
wait "$TCPDUMP_PID"
```

为了触发本地 loopback 流量，可以在抓包开始后访问本机 HTTP 服务。轮转发生时，tcpdump 会调用 helper；helper 以 UID 0 执行，因此能够读取 root-only 文件并将其写入 james 可读取的位置。之后读取复制出来的文件即可取得 Root Flag。

本 Lab 的 CI 以 james 身份运行 sudo tcpdump，验证 post-rotation helper 实际以有效 UID 0 执行，并验证该 helper 对 /root/root.txt 具有读取权限。Root Flag 文件本身的值也由独立的 Manifest/镜像一致性检查验证。该测试是针对提权机制的阶段验证，不是从 Web 入口开始的连续攻击链 E2E。

### 原理与漏洞根因

sudoers 授权的是一个功能复杂的网络抓包程序，却没有限制其参数。tcpdump 的 post-rotate 功能允许在文件轮转时启动外部命令；当用户可以同时控制 helper 路径与执行身份时，原本的抓包权限就转化为任意 root 命令执行能力。

危险点不在 tcpdump 能否读取网络数据，而在于 sudo 规则允许 james 自由组合 -z 与 -Z 等选项。即使命令路径固定为 /usr/sbin/tcpdump，只要参数不受限制，用户仍然可以改变它执行的操作。

### 防护、修复与边界

最直接的修复是移除对 tcpdump 的无参数 sudo 授权。若业务确实需要抓包，应使用 root 所有、不可由用户修改的 wrapper，固定接口、输出目录、轮转策略和 helper 行为；不要接受调用者提供的任意 -z 命令，也不要允许调用者控制运行身份。更好的方案是由专用服务账户负责抓包，只向用户提供受限的结果文件。

tcpdump -z 和 -Z 的语义可参照官方手册：https://man7.org/linux/man-pages/man8/tcpdump.8.html。
<!-- TTP-WRITEUP:STAGE:END root-flag -->

## 全链回顾

Strutted 的信任边界按顺序跨越三个不同身份：旧版 Struts 文件上传参数绑定允许文件名路径遍历，Tomcat Web 进程因此执行 JSP；Tomcat 可读配置中的凭据被复用为 james 的 SSH 密码；james 又拥有未限制参数的 sudo tcpdump 权限，能够通过 post-rotation helper 以 root 身份执行命令。

三枚 Flag 分别对应 Tomcat 应用服务账户、james 普通用户和 root。Web Challenge 覆盖 Web 与 User 两个前置阶段；Linux Privilege Escalation Challenge 复用 User 阶段并继续到 Root。当前 CI 已对普通业务、Struts 执行、SQLite Web Flag、SSH 登录和 tcpdump helper 分别验证；没有把这些独立验证描述成一次连续的玩家侧全链 E2E。