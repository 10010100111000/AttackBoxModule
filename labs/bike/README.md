# Bike — 单容器教学靶机

根据 HTB Bike 的公开页面行为与漏洞资料重建。**仅限本机隔离网络，禁止公网部署。**

## 组件与端口

- Node.js 20
- Express 4.18.2
- Handlebars 4.1.1（故意保留受影响版本）
- HTTP：容器端口 80
- SSH：容器端口 22，仅提供可枚举的 SSH banner；登录认证已禁用

## 启动

\`\`\`bash
docker build -t bike-lab .
docker run -d --name bike-lab --restart unless-stopped \\
  -p 127.0.0.1:8080:80 -p 127.0.0.1:2222:22 bike-lab
\`\`\`

浏览器访问 \`http://127.0.0.1:8080/\`。端口只绑定到宿主机回环地址，不要改为公网监听。

## 健康检查

\`\`\`bash
docker ps --filter name=bike-lab
docker inspect --format '{{json .State.Health}}' bike-lab
curl -i http://127.0.0.1:8080/healthz
\`\`\`

正常响应：

\`\`\`json
{"status":"ok","services":{"web":"ok","ssh":"ok"}}
\`\`\`

Dockerfile 的 HEALTHCHECK 检查 HTTP \`/healthz\` 与 SSH 握手。Docker 原生不会因为容器状态变成 \`unhealthy\` 就自动重启容器；\`--restart\` 主要处理容器进程退出。

## 正常业务核对

\`\`\`bash
curl -i http://127.0.0.1:8080/
curl -i -X POST --data-urlencode 'email=test@example.com' http://127.0.0.1:8080/
\`\`\`

页面提供单页邮件通知表单。提交普通值后，应用在响应页面中回显该值；该流程不提供真实邮件投递功能。

## Flag

发布版本 \`0.1.0\` 的 Flag Manifest 位于 \`flags/releases/0.1.0.json\`，构建种子为 \`flags/root.txt\`，镜像内目标文件为 \`/root/flag.txt\`。Manifest、种子和所有关联 Challenge 的 Flag 答案必须保持一致。已发布版本不可原地轮换；需要新 Flag 时使用新版本，并在同一 PR 中提交对应 Manifest、种子和所有关联答案。

## 停止与删除

\`\`\`bash
docker rm -f bike-lab
\`\`\`

## 运行限制

- Web 进程故意以 root 身份运行，以保留原题的命令执行权限边界；不要将该镜像部署到公网。
- Handlebars 4.1.1 是漏洞复现条件。升级模板引擎后，不能期待原有利用链继续成立。
- 原题 Node.js 的精确版本未从可访问的公开资料中确认；Node.js 20 是 TTP 重建环境使用的版本。
