# Base Lab

## 运行环境

- Web：`php:7.2-apache`，运行 Apache 与 PHP 7.2。
- SSH：OpenSSH Server，TCP `22`。
- HTTP：Apache，TCP `80`。
- 系统工具：GNU `find`、`sudo`。
- 本地账户：`john`。
- Apache 目录列表在靶场所需目录中启用。
- `john` 的 sudoers 规则仅列出 `/usr/bin/find`；运行该命令时仍需通过 sudo 认证。
- 联系表单通过 `POST /contact.php` 写入 `/var/lib/base/contact-messages.jsonl`。不发送电子邮件，数据保存在容器本地，容器重建后会丢失。
- 不依赖运行时 Flag 注入；User / Root Flag 在构建阶段写入镜像。

## 构建与启动

从仓库根目录执行：

~~~bash
$ docker build --pull -t ttp-base -f labs/base/Dockerfile labs/base
$ docker run -d --rm --name ttp-base \
    -p 127.0.0.1:8080:80 \
    -p 127.0.0.1:2222:22 \
    ttp-base
$ docker ps --filter name=ttp-base
~~~

访问 `http://127.0.0.1:8080/`。本地 SSH 映射端口为 `2222`。

检查健康状态与日志：

~~~bash
$ docker inspect --format '{{.State.Health.Status}}' ttp-base
$ docker logs --tail 80 ttp-base
~~~

停止容器：

~~~bash
$ docker rm -f ttp-base
~~~

不要将该故意包含漏洞的镜像暴露到公网；只应在隔离的训练网络中运行。

## Flag 管理

Flag 由 `scripts/generate_base_release.py` 按版本生成，并写入版本 Manifest：

- `labs/base/user_flag.txt`
- `labs/base/root_flag.txt`
- `labs/base/flags/releases/<version>.json`

Dockerfile 将两枚 Flag 分别烘焙到 `/home/john/user.txt` 和 `/root/root.txt`，并设置对应文件权限。Entrypoint 不生成、轮换或接受运行时 Flag 覆盖。

需要创建新版本时，必须在专用的 PR 分支上执行生成流程，再审查并提交 Manifest、Flag 文件和 Challenge Quiz 答案。禁止在 `main` 上运行 Flag 发布工作流；`base-release.yml` 对 `main` 有显式保护。

~~~bash
$ python3 scripts/generate_base_release.py --version 0.2.0
~~~

重复使用相同版本会复用现有 Manifest；只有使用新版本号才会生成新的一对 Flag。

## 构建注意事项

基础镜像使用 PHP 7.2 以保留目标运行时行为。Dockerfile 使用 Debian 归档仓库安装旧版系统依赖；构建时需要能够访问 Docker Registry 和 Debian Archive。