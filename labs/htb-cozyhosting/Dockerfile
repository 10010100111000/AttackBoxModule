FROM node:20-bookworm-slim AS ui-assets
WORKDIR /assets
COPY package.json ./
RUN npm install --ignore-scripts --no-audit --no-fund

FROM maven:3.9.9-eclipse-temurin-17 AS build
WORKDIR /build
COPY pom.xml ./
RUN mvn -B -ntp dependency:go-offline
COPY src ./src
COPY --from=ui-assets /assets/node_modules/@tabler/core/dist ./src/main/resources/static/vendor/tabler
RUN mvn -B -ntp -DskipTests package

FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive
ENV LANG=C.UTF-8
ENV LC_ALL=C.UTF-8

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      bash ca-certificates curl nginx \
      openjdk-17-jre-headless openssh-client openssh-server \
      postgresql-14 postgresql-client-14 sudo procps \
 && rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/* \
 && install -d -m 0755 /app /opt/cozy /run/sshd

RUN groupadd --gid 1000 josh \
 && useradd --uid 1000 --gid 1000 --create-home --home-dir /home/josh --shell /bin/bash josh \
 && groupadd --gid 1001 app \
 && useradd --uid 1001 --gid 1001 --create-home --home-dir /home/app --shell /bin/bash app \
 && usermod --password '$6$cozyhostmanchest$Ib1/FgUsyVy63uuEslXSCRCZfLZ5f9gz/hZ0m8rQETceFr3mbHueYYrVbZgamIt.8IhAB1XTTb.HXqmysXhaj1' josh \
 && printf '%s\n' 'josh ALL=(root) /usr/bin/ssh *' > /etc/sudoers.d/josh \
 && chmod 0440 /etc/sudoers.d/josh

COPY --from=build /build/target/cloudhosting-0.0.1.jar /app/cloudhosting-0.0.1.jar
COPY config/nginx-default.conf /etc/nginx/sites-available/default
COPY config/sshd_config /etc/ssh/sshd_config
COPY scripts/start-cozyhosting.sh /usr/local/sbin/start-cozyhosting
COPY scripts/seed.sql /opt/cozy/seed.sql
COPY flags/user.txt /home/josh/user.txt
COPY flags/root.txt /root/root.txt

RUN set -eux; \
    chown root:root /app/cloudhosting-0.0.1.jar; \
    chmod 0444 /app/cloudhosting-0.0.1.jar; \
    ssh-keygen -q -t rsa -b 3072 -N '' -f /app/id_rsa; \
    chown app:app /app/id_rsa /app/id_rsa.pub; \
    chmod 0600 /app/id_rsa; \
    chmod 0644 /app/id_rsa.pub; \
    chown -R josh:josh /home/josh; \
    chmod 0750 /home/josh; \
    chmod 0600 /home/josh/user.txt; \
    chown root:root /root/root.txt; \
    chmod 0600 /root/root.txt; \
    chown -R root:root /opt/cozy; \
    chmod 0700 /opt/cozy; \
    chmod 0600 /opt/cozy/seed.sql; \
    chown root:root /usr/local/sbin/start-cozyhosting; \
    chmod 0700 /usr/local/sbin/start-cozyhosting; \
    sed -i "s/^#listen_addresses =.*/listen_addresses = '127.0.0.1'/" /etc/postgresql/14/main/postgresql.conf; \
    nginx -t; \
    sshd -t; \
    java -version 2>&1 | grep -F '17.'

EXPOSE 22 80

HEALTHCHECK --interval=15s --timeout=8s --start-period=45s --retries=5 \
  CMD bash -ec 'curl -fsS http://127.0.0.1/actuator/health | grep -q "\"status\":\"UP\"" && pg_isready -h 127.0.0.1 -p 5432 -U postgres >/dev/null && pgrep -x sshd >/dev/null'

CMD ["/usr/local/sbin/start-cozyhosting"]
