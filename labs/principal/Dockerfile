# syntax=docker/dockerfile:1.7
ARG PAC4J_VERSION=6.0.3
FROM maven:3.9.9-eclipse-temurin-17-alpine AS build
ARG PAC4J_VERSION
WORKDIR /build
COPY pom.xml .
RUN set -eu; \
    for attempt in 1 2 3 4 5; do \
      if mvn -B -ntp -Dpac4j.version=$PAC4J_VERSION dependency:go-offline; then exit 0; fi; \
      if [ "$attempt" -eq 5 ]; then exit 1; fi; \
      echo "Maven Central fetch failed; retrying in $((attempt * 15)) seconds (attempt $attempt/5)"; \
      sleep "$((attempt * 15))"; \
    done
COPY src/ src/
RUN mvn -B -ntp -DskipTests -Dpac4j.version=$PAC4J_VERSION package \
 && test -s target/principal.jar

FROM eclipse-temurin:17-jre-noble AS runtime
ARG PAC4J_VERSION=6.0.3
ENV PAC4J_VERSION=$PAC4J_VERSION
ENV JAVA_TOOL_OPTIONS="-XX:MaxRAMPercentage=65 -XX:+ExitOnOutOfMemoryError"
ARG DEBIAN_FRONTEND=noninteractive
RUN apt-get update \
 && apt-get install -y --no-install-recommends openssh-server openssh-client curl netcat-openbsd passwd util-linux ca-certificates openssl \
 && rm -rf /var/lib/apt/lists/* \
 && groupadd --system deployers \
 && groupadd --system svc-deploy \
 && useradd --uid 1001 --create-home --home-dir /home/svc-deploy --shell /bin/bash --gid svc-deploy --groups deployers svc-deploy \
 && printf '%s\n' 'svc-deploy:$6$ttpprinc$GlBDfbr0V22cbFe5af7zGJga9BdcEjevkJDk6bWtkPyidZBXtA0JjnZ2FxRvU1ZegvIPJ1nUvNPQ0Ccfc54VN/' | chpasswd -e \
 && ROOT_PASSWORD="$(openssl rand -hex 32)" \
 && printf 'root:%s\n' "$ROOT_PASSWORD" | chpasswd \
 && unset ROOT_PASSWORD \
 && useradd --system --uid 10001 --create-home --home-dir /var/lib/principal --shell /usr/sbin/nologin principal \
 && mkdir -p /opt/principal/flags /opt/principal/ssh /opt/principal/deploy /etc/ssh/sshd_config.d /run/sshd \
 && chown principal:principal /opt/principal/flags /var/lib/principal \
 && chmod 0700 /opt/principal/flags \
 && chmod 0750 /var/lib/principal /home/svc-deploy \
 && chown root:deployers /opt/principal/ssh \
 && chmod 2750 /opt/principal/ssh
WORKDIR /opt/principal
COPY --from=build /build/target/principal.jar /opt/principal/app.jar
COPY flags/web.txt /opt/principal/flags/web.txt
COPY flags/user.txt /home/svc-deploy/user.txt
COPY flags/root.txt /root/root.txt
COPY config/sshd_config /etc/ssh/sshd_config
COPY config/60-principal.conf /etc/ssh/sshd_config.d/60-principal.conf
COPY config/ssh-ca-readme.txt /opt/principal/ssh/README.txt
COPY config/deploy.sh /opt/principal/deploy/deploy.sh
COPY scripts/entrypoint.sh /usr/local/bin/principal-entrypoint
RUN chown root:root /opt/principal/app.jar /etc/ssh/sshd_config /root/root.txt /opt/principal/deploy /opt/principal/deploy/deploy.sh \
 && chmod 0444 /opt/principal/app.jar \
 && chmod 0750 /opt/principal/deploy \
 && chmod 0700 /opt/principal/deploy/deploy.sh \
 && chown root:principal /opt/principal/flags/web.txt \
 && chmod 0440 /opt/principal/flags/web.txt \
 && chown root:svc-deploy /home/svc-deploy/user.txt \
 && chmod 0440 /home/svc-deploy/user.txt \
 && chmod 0600 /root/root.txt \
 && chown root:deployers /opt/principal/ssh/README.txt /etc/ssh/sshd_config.d/60-principal.conf \
 && chmod 0640 /opt/principal/ssh/README.txt /etc/ssh/sshd_config.d/60-principal.conf \
 && chmod 0644 /etc/ssh/sshd_config \
 && chmod 0755 /usr/local/bin/principal-entrypoint \
 && ssh-keygen -A \
 && /usr/sbin/sshd -t \
 && rm -f /etc/ssh/ssh_host_*_key /etc/ssh/ssh_host_*_key.pub
EXPOSE 22 8080
HEALTHCHECK --interval=20s --timeout=5s --start-period=45s --retries=3 \
  CMD ["sh","-c","curl -fsS http://127.0.0.1:8080/health | grep -Fxq ok && nc -z 127.0.0.1 22"]
ENTRYPOINT ["/usr/local/bin/principal-entrypoint"]
