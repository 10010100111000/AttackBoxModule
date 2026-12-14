---
category: Web Security
tags:
  - XXE
summary: 编辑团队通过文章导入流程整理外部草稿。导入内容会经过哪些处理？
level: medium
lab: nodeblog
---

NodeBlog 的编辑团队会通过文章导入流程整理外部草稿。请从靶机初始状态开始，自行侦察并访问公开博客，沿着真实作者访问流程进入文章编辑区域，再评估 XML 导入功能对文章内容的处理方式，确认是否有超出预期的信息被带入编辑页面。题面不预先提供域名、端口清单、作者会话或已有访问凭据。

**访问入口：** http://<TARGET_IP>:5000/

~~~quiz
title: Flag 01 — Staff Notes Review
kind: flag
prompt: |
  完成作者访问阶段，提交受限内容中保存的完整 Flag。
answer: "TTP{y6txbhboebhld66l}"
match: trim
~~~

~~~quiz
title: Flag 02 — Import Result
kind: flag
prompt: |
  完成文章导入流程的评估，提交其中保存的第二枚完整 Flag。
answer: "TTP{fdfh3urqvpj35dcd}"
match: trim
~~~
