---
category: Web Security
tags:
  - File Upload
  - Password Cracking
  - Information Disclosure
summary: GreenHorn 的内容站点与项目仓库分开维护。检查公开项目资料与站点管理功能，确认两者之间是否存在可被利用的信任关系。
level: easy
lab: greenhorn
---

GreenHorn 的内容站点和项目协作服务由同一团队维护。最近，站点管理凭据的来源需要复核。请从公开入口开始，检查与站点有关的项目资料，并确认管理后台的模块管理功能是否存在风险。

将 \`greenhorn.ttp\` 映射到目标地址后，从以下 Web 入口开始：

- \`http://greenhorn.ttp/\`
- \`http://greenhorn.ttp:3000/\`

取得站点服务账户的 Web Flag，即完成本题。

~~~quiz
title: 确认内容管理系统版本
kind: question
prompt: |
  GreenHorn 内容站点实际运行的 Pluck CMS 版本是什么？
answer: "4.7.18"
match: trim
hint: |
  从站点页面信息或管理登录页的公开信息确认产品版本。
~~~

~~~quiz
title: 确认 Gitea 版本
kind: question
prompt: |
  项目协作服务运行的 Gitea 版本是什么？
answer: "1.21.11"
match: trim
hint: |
  查看 Gitea 页面底部的版本信息。
~~~

~~~quiz
title: 识别 Pluck 登录哈希算法
kind: question
prompt: |
  Pluck 登录处理代码使用哪种哈希算法验证管理员口令？
answer: "SHA-512"
match: trim
hint: |
  确认摘要算法后，可使用 John the Ripper 或 Hashcat 对常用密码字典进行离线审计；不要把摘要直接当作明文口令。
~~~

~~~quiz
title: 确认 PHP 执行身份
kind: question
prompt: |
  通过模块上传取得 PHP 代码执行后，代码实际以哪个 Linux 服务账户运行？
answer: "www-data"
match: trim
hint: |
  使用无害的身份查询命令确认 Web 服务进程的执行账户。
~~~

~~~quiz
title: 提交 GreenHorn Web Flag
kind: flag
prompt: |
  利用 Pluck 模块管理功能取得 Web 服务账户的代码执行权限，并提交该权限边界中的完整 Flag。
answer: "TTP{greenhorn_web_4d8c2a7f}"
match: trim
hint: |
  先确认上传文件的服务端处理方式，再验证保存后的 PHP 文件是否会被 Web 服务解释执行。
~~~
