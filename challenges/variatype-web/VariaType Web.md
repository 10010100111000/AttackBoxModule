---
summary: "VariaType 为设计师提供字体生成和交付服务。公开工作室与客户门户看似各自独立，却共同参与同一条业务流程。"
level: medium
lab: variatype
category: Web Security
tags:
  - Git Exposure
  - File Upload
  - Path Traversal
  - FontTools
---

VariaType 为独立设计师和产品团队提供字体工程服务。公开站点负责字体生成，客户门户用于查看验证结果和获取交付文件。工作室希望确认，外部提交的字体资料在处理和交付过程中是否始终受到正确保护。

请从正常的字体生成和客户访问流程开始，对公开业务进行安全审查，并确认处理门户请求的 Linux 服务账户。

**公开入口：** `http://<TARGET_IP>:80/`（TCP 80）。先只将公开站点主机名映射到靶机地址：

~~~text
<TARGET_IP> variatype.ttp
~~~

客户验证门户使用独立虚拟主机，请从公开站点开始发现其入口；不要预先添加未发现的主机名。

~~~quiz
title: 确认字体服务的执行身份
kind: question
prompt: |
  提交处理 PHP 请求的 Linux 账户名称。
answer: "www-data"
match: trim
hint: |
  公开站点与客户门户使用不同的 Host 路由。先确认门户入口，再通过其正常登录和文件访问流程观察 PHP-FPM 实际运行身份。
~~~