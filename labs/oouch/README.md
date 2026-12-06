# Oouch

**Status:** implementation branch opened; source lock and application implementation in progress.
**Source:** HTB Oouch, Linux / Hard, released 2020-02-29.
**Primary reference:** https://herolab.usd.de/hack-the-box-oouch-writeup/

## Target scope

One isolated Linux Docker target preserving the complete Oouch chain:
- anonymous FTP discovery;
- Flask consumer and Django OAuth2 authorization server;
- consumer account-link CSRF;
- authorization-server CSRF;
- OAuth application registration, authorization-code exchange and protected profile/SSH APIs;
- public SSH qtc account;
- loopback-only second SSH hop to qtc-app;
- uWSGI Unix-socket trust boundary;
- real private system D-Bus and root-owned command-injection service;
- target-container Root Flag.

This is not a Web-only variant. The Web, User, internal SSH pivot and Root stages remain part of the same target.

## Runtime topology

The original machine used separate application and MySQL containers and a host-level D-Bus service. The current Lab runtime uses one image:
- TCP/21: anonymous FTP, read-only project.txt;
- TCP/22: public qtc SSH;
- TCP/5000: Nginx → Flask consumer;
- TCP/8000: Nginx → Django authorization server;
- 127.0.0.1:2222: internal-only qtc-app SSH;
- loopback-only uWSGI sockets;
- one MariaDB daemon with separate Consumer and Authorization schemas/users;
- private system D-Bus and root-owned Oouch-compatible service.

The internal qtc-app SSH service preserves the second credential pivot as a distinct user/filesystem boundary, but it is not a second Docker network namespace. The private D-Bus service obtains UID 0 only inside the target container, never Worker-host root.

## Business surface to implement

### Consumer (Flask)
- public landing and login;
- registration with username enumeration for existing qtc;
- authenticated profile and connected OAuth accounts;
- OAuth connection and OAuth login;
- administrator-only Documents page;
- Contact form with normal message submission and administrator URL review;
- About/help and working navigation.

### Authorization Server (Django OAuth Toolkit)
- registration and login;
- profile form containing SSH connection information;
- normal OAuth client consent screen and authorization-code flow;
- application registration for developer users;
- token endpoint;
- protected get_user and get_ssh resource endpoints.

All forms and data must work as normal business features before the vulnerabilities are exercised. The administrator URL visitor must be deterministic and use separate consumer/auth-server sessions; do not reproduce the original unintended cookie-scope shortcut.

## Current source pins

The consumer direct dependencies are copied from the published original requirements list. Django/Django OAuth Toolkit pins are reconstruction candidates chosen for the Python 3.6 / Django 1.11 compatibility range, not verified original versions. See source-lock.json for the distinction between confirmed evidence and reconstruction choices.

## Security boundaries

- D-Bus bus name: htb.oouch.Block
- Object path: /htb/oouch/Block
- Interface: htb.oouch.Block
- Method: Block(string)
- only www-data may call the service; qtc and qtc-app cannot call it directly;
- qtc-app can access /tmp/uwsgi.socket, which is used by the actual Flask www-data process;
- no host D-Bus socket, Docker socket, host mount, --privileged or NET_ADMIN;
- root.txt is target-container root only.

## Flags and Challenges

Provisional stages:
1. Web Flag: the protected administrator document store after the OAuth consumer CSRF.
2. User Flag: /home/qtc/user.txt after the OAuth authorization-server CSRF and SSH key retrieval.
3. Root Flag: /root/root.txt after qtc-app → uWSGI → www-data → D-Bus → target UID 0.

Finalize exact Challenge documents and versioned Flag manifest only after the real player path and ordinary business workflows are implemented and verified.
