---
category: Linux Fundamentals
level: medium
lab: footprinting
summary: 枚举 rsync daemon 模块，审计公开发布包中的凭据材料，并验证认证归档模块的读取与写入边界。
tags:
  - rsync
  - Service Enumeration
  - Credential Auditing
  - Password Cracking
---
# 发布归档同步

Northstar 的旧发布流水线曾通过独立的文件同步服务向内部节点分发构建产物。迁移后，原有同步入口仍然保留，部分部署材料也没有随旧流程一起清理。

请检查服务公开的模块与归档内容，确认部署材料是否暴露了其他同步账户的凭据，并验证认证后能够访问的资源及其权限范围。

~~~quiz
title: 公开发布模块
kind: question
prompt: rsync daemon 中保存公开发布文件的模块名称是什么？
answer: "releases"
hint: 先枚举 daemon 根路径公开的模块，再查看模块列表。
match: trim
~~~

~~~quiz
title: 受限归档模块
kind: question
prompt: 部署记录中提到的受限财务归档模块名称是什么？
answer: "finance"
hint: 检查公开发布模块中的 deployment-note.txt。
match: trim
~~~

~~~quiz
title: 同步账户
kind: question
prompt: 访问受限归档模块时需要使用的 rsync 用户名是什么？
answer: "finance_ro"
hint: 查看公开部署记录中的 Service account 字段。
match: trim
~~~

~~~quiz
title: 凭据摘要算法
kind: question
prompt: legacy-sync.sha256 文件保存的是哪种摘要算法的结果？
answer: "SHA-256"
hint: 根据摘要长度与十六进制格式判断。
match: trim
~~~

~~~quiz
title: Hashcat 模式编号
kind: question
prompt: 使用 Hashcat 审计该 SHA-256 摘要时，应选择哪个模式编号？
answer: "1400"
hint: 使用普通 SHA-256 的 Hashcat 模式，而不是带用户名的变体。
match: trim
~~~

~~~quiz
title: 恢复出的同步口令
kind: question
prompt: 对公开的同步账户摘要进行离线审计后，恢复出的明文口令是什么？
answer: "password"
hint: 使用正确的 Hashcat 模式和常见口令候选。
match: trim
~~~

~~~quiz
title: 归档模块写入策略
kind: question
prompt: 使用 finance_ro 认证后，finance 模块允许写入文件吗？请回答 yes 或 no。
answer: "no"
hint: 尝试向模块上传一个临时文件，并观察 daemon 的响应。
match: trim
~~~

~~~quiz
title: 公开发布标记
kind: flag
prompt: 提交你从 releases 模块的 release-index.txt 文件中取得的完整标记值。
answer: "TTP{footprinting_rsync_2c83e5}"
hint: 下载公开发布索引并检查其内容。
match: trim
~~~

~~~quiz
title: 财务归档标记
kind: flag
prompt: 使用恢复出的 finance_ro 凭据读取 finance 模块中的 quarterly-archive.txt，提交其中的完整标记值。
answer: "TTP{footprinting_rsync_private_7e42b1}"
hint: 先恢复同步账户口令，再访问受限归档模块。
match: trim
~~~
