# CampusHub UI Prototype

本目录包含第一轮静态页面原型，尚未接入 PHP、Node.js、Python 后端，也不代表任何真实身份认证或业务操作已经实现。

## 页面

- `index.html`：学校公共门户；
- `login.html`：Campus IDP 登录页；
- `student.html`：学生中心；
- `teacher.html`：教师工作台；
- `admin.html`：学校管理控制台；
- `assets/campus.css`：共享视觉样式。

## 预览

从仓库根目录运行任意静态 HTTP 服务，例如：

```sh
python3 -m http.server 8088 --directory labs/campus-hub/prototype
```

然后访问 `http://127.0.0.1:8088/`。也可以直接打开各 HTML 文件。

页面通过固定版本 CDN 引入 Bootstrap 5.3.3 和 Bootstrap Icons 1.11.3。正式靶机应评估将依赖 vendoring 到镜像，以便离线运行和固定供应链版本。

## 原型边界

- 所有用户、统计、课程、通知和审计记录均为虚构展示数据。
- 页面链接中的未完成业务入口是视觉占位，不是可用功能。
- IDP 登录按钮只显示原型提示，不会发送认证请求。
- SSO 必须在后续真实实现 OIDC Authorization Code + PKCE 后才能宣称可用。
- 本轮重点检查页面层级、导航、响应式布局和统一视觉，不验收后端安全或业务功能。
