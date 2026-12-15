# syntax=docker/dockerfile:1.7
FROM maven:3.9.9-eclipse-temurin-17 AS build
RUN apt-get update && apt-get install -y --no-install-recommends zip && rm -rf /var/lib/apt/lists/*
WORKDIR /workspace
COPY pom.xml .
COPY src ./src
COPY download ./download
COPY flags/web.txt ./flags/web.txt
COPY README.md .
RUN set -eu; \
    attempt=1; \
    until mvn -B -Dmaven.wagon.http.retryHandler.count=5 -DskipTests package; do \
      if [ "$attempt" -ge 4 ]; then exit 1; fi; \
      attempt=$((attempt + 1)); sleep 12; \
    done; \
    mkdir -p /out /bundle \
 && cp target/strutted-1.0.0.war /out/ROOT.war \
 && cp flags/web.txt /out/web.flag \
 && cp -a pom.xml src download README.md /bundle/ \
 && (cd /bundle && zip -qr /out/strutted.zip .)

FROM ubuntu:22.04
ARG UBUNTU_SNAPSHOT=20261214T180000Z
ENV DEBIAN_FRONTEND=noninteractive JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64 CATALINA_HOME=/usr/share/tomcat9 CATALINA_BASE=/var/lib/tomcat9
# Freeze Jammy repositories immediately before the 2026-12-14 nginx .25 security publication.
# This keeps the intended .24 package family and its matching nginx-core dependency reproducible.
# Bootstrap the HTTPS trust store from the base Jammy archive before using snapshot.ubuntu.com.
RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates \
 && rm -rf /var/lib/apt/lists/* \
 && sed -i "s|^deb |deb [snapshot=${UBUNTU_SNAPSHOT}] |" /etc/apt/sources.list \
 && apt-get update \
 && apt-get install -y --no-install-recommends \
      openjdk-17-jre-headless=17.0.21.1+2-1~22.04.1 \
      tomcat9=9.0.58-1ubuntu0.2 \
      nginx=1.18.0-6ubuntu14.25 \
      openssh-server=1:8.9p1-3ubuntu0.18 \
      tcpdump=4.99.1-3ubuntu0.2 \
      sudo curl sqlite3 zip tini procps util-linux \
 && rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*
RUN rm -rf /var/lib/tomcat9/webapps/* /var/lib/tomcat9/work/* \
 && install -d -o tomcat -g tomcat -m 0750 /var/lib/tomcat9/webapps /var/lib/tomcat9/temp /var/lib/strutted/data /var/lib/strutted/download \
 && install -d -o root -g tomcat -m 0770 /etc/strutted \
 && install -d -o root -g root -m 0755 /run/sshd
COPY --from=build --chown=root:tomcat /out/ROOT.war /var/lib/tomcat9/webapps/ROOT.war
COPY --from=build --chown=tomcat:tomcat /out/strutted.zip /var/lib/strutted/download/strutted.zip
COPY --from=build --chown=root:tomcat --chmod=0640 /out/web.flag /etc/strutted/web.flag
COPY config/nginx.conf /etc/nginx/sites-available/default
COPY config/server.xml /etc/tomcat9/server.xml
COPY config/tomcat-users.xml /etc/tomcat9/tomcat-users.xml
COPY config/sshd_config /etc/ssh/sshd_config
COPY config/sudoers.d/james-tcpdump /etc/sudoers.d/james-tcpdump
COPY scripts/setenv.sh /usr/share/tomcat9/bin/setenv.sh
COPY scripts/entrypoint.sh /usr/local/bin/strutted-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/strutted-healthcheck
COPY flags/user.txt /tmp/strutted-user.txt
COPY flags/root.txt /tmp/strutted-root.txt
RUN set -eux; \
    useradd --create-home --uid 1000 --shell /bin/bash james; \
    printf 'james:IT14d6SSP81k\n' | chpasswd; \
    install -o james -g james -m 0600 /tmp/strutted-user.txt /home/james/user.txt; \
    install -o root -g root -m 0600 /tmp/strutted-root.txt /root/root.txt; \
    rm -f /tmp/strutted-user.txt /tmp/strutted-root.txt; \
    chmod 0750 /home/james; \
    chown root:tomcat /etc/tomcat9/tomcat-users.xml; chmod 0640 /etc/tomcat9/tomcat-users.xml; \
    chown root:root /etc/sudoers.d/james-tcpdump; chmod 0440 /etc/sudoers.d/james-tcpdump; \
    TCPDUMP_BIN="$(command -v tcpdump)"; \
    if [ "$TCPDUMP_BIN" != "/usr/sbin/tcpdump" ]; then ln -sfn "$TCPDUMP_BIN" /usr/sbin/tcpdump; fi; \
    visudo -cf /etc/sudoers.d/james-tcpdump; \
    chmod 0755 /usr/local/bin/strutted-entrypoint /usr/local/bin/strutted-healthcheck /usr/share/tomcat9/bin/setenv.sh; \
    chown -R tomcat:tomcat /var/lib/tomcat9/webapps /var/lib/strutted; \
    test -x /usr/sbin/tcpdump; test -f /usr/share/tomcat9/bin/catalina.sh; nginx -t
EXPOSE 22 80
HEALTHCHECK --interval=20s --timeout=6s --start-period=150s --retries=8 CMD ["/usr/local/bin/strutted-healthcheck"]
STOPSIGNAL SIGTERM
ENTRYPOINT ["/usr/bin/tini","--","/usr/local/bin/strutted-entrypoint"]
