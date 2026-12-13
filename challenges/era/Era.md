---
summary: "设计稿从工作室交到客户手中，途中由谁保管？"
level: medium
lab: era
---

# 工作室运营

Era 设计工作室用官网展示作品，用文件平台交付设计稿。项目成员可以在线管理和下载文件。

访问入口为 `http://era.test/`。请在本机 `hosts` 文件中将以下域名映射到靶机 IP。

`era.test`、`file.era.test`

~~~quiz
title: 项目归档
kind: flag
prompt: |
  提交文件平台归档材料中的完整 Archive Flag。
answer: "TTP{4rht22etlbor44mu}"
match: trim
hint: 比较文件展示的业务范围与实际可访问范围。
~~~

~~~quiz
title: 成员身份
kind: flag
prompt: |
  提交文件平台管理员业务区域中的完整 Identity Flag。
answer: "TTP{v474xfgkr6kn7sou}"
match: trim
hint: 观察账户维护操作与身份之间的关联。
~~~

~~~quiz
title: 文件服务
kind: flag
prompt: |
  提交文件传输服务部署资料中的完整 FTP Flag。
answer: "TTP{37ccqul6fhuaste7}"
match: trim
hint: 比较不同业务服务的账户使用范围。
~~~

~~~quiz
title: 本地账户
kind: flag
prompt: |
  提交本地账户持有的完整 Flag。
answer: "TTP{4t5ieypauufs2rbt}"
match: trim
hint: 留意文件平台功能和主机访问之间的关系。
~~~

~~~quiz
title: 最终提交 · 签名审核
kind: flag
prompt: |
  提交与签名审核对应的完整 Flag。
answer: "TTP{q7ffyssqih7xosbr}"
match: trim
hint: 比较维护功能的检查结果与其信任的内容。
~~~
