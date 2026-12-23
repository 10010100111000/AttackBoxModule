FROM --platform=linux/amd64 flink:2.0.0-scala_2.12-java21@sha256:3ad4cbfd2a5cc4c2e22aa760b54b90955e43d2bfe09616888955fa13bb399c1c AS flink-dist
FROM --platform=linux/amd64 eclipse-temurin:21-jre-jammy@sha256:48841ca9a17ccf207f8dcdb68fb35032e1994620c3a2458868ffbcd5afe9c3ba
ENV JAVA_HOME=/opt/java/openjdk FLINK_HOME=/home/david/flink FLINK_CONF_DIR=/home/david/flink/conf
ENV PATH=/home/david/flink/bin:/opt/java/openjdk/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends openssh-server sudo procps util-linux curl ca-certificates && rm -rf /var/lib/apt/lists/* && groupadd -g 1000 david && useradd -u 1000 -g 1000 -m -d /home/david -s /bin/bash david && ln -sf /opt/java/openjdk/bin/java /usr/bin/java
COPY --from=flink-dist /opt/flink/ /home/david/flink/
COPY config/config.yaml /home/david/flink/conf/config.yaml
COPY config/sshd_config /etc/ssh/sshd_config
COPY scripts/entrypoint.sh /usr/local/sbin/flink-entrypoint
COPY scripts/healthcheck.sh /usr/local/sbin/flink-healthcheck
COPY flags/user.txt /home/david/local.txt
COPY flags/root.txt /root/proof.txt
RUN chown -R root:root /home/david/flink && chmod -R a-w /home/david/flink && install -d -o david -g david -m 0750 /home/david/flink/log /home/david/flink/tmp && chown david:david /home/david/local.txt && chmod 0400 /home/david/local.txt && chmod 0400 /root/proof.txt && passwd -l david && printf '%s\n' 'david ALL=(root) NOPASSWD: /home/david/flink/bin/flink' >/etc/sudoers.d/david-flink && chmod 0440 /etc/sudoers.d/david-flink && visudo -cf /etc/sudoers && chmod 0755 /usr/local/sbin/flink-entrypoint /usr/local/sbin/flink-healthcheck && install -d -m 0755 /run/sshd && /usr/sbin/sshd -t
EXPOSE 22 8081
HEALTHCHECK --interval=15s --timeout=10s --start-period=90s --retries=6 CMD ["/usr/local/sbin/flink-healthcheck"]
ENTRYPOINT ["/usr/local/sbin/flink-entrypoint"]
