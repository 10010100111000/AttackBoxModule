FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive TZ=UTC

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      ca-certificates curl nginx openssh-server sudo \
      ruby ruby-sinatra ruby-webrick sqlite3 tini \
 && rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/* \
 && groupadd --gid 1001 susan \
 && useradd --uid 1001 --gid 1001 --create-home --shell /bin/bash susan \
 && usermod -aG sudo,mail susan \
 && usermod -p '$6$ttpperfection$DNj9KTGeDQ.nTez1rTAz08LR0bESkok8M3gjGi8B0BSWF0JwNFdWAQN/vdyttVvWzZhSWDpy9l1OPGNx4IycF.' susan \
 && mkdir -p /run/sshd /var/log/perfection /var/mail

COPY app/ /home/susan/ruby_app/
COPY mail/susan /var/mail/susan
COPY config/nginx.conf /etc/nginx/sites-available/default
COPY config/sshd.conf /etc/ssh/sshd_config.d/00-perfection.conf
COPY scripts/entrypoint.sh /usr/local/bin/perfection-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/perfection-healthcheck
COPY scripts/seed_database.sh /usr/local/bin/perfection-seed-database
COPY flags/user.txt /home/susan/user.txt
COPY flags/root.txt /root/root.txt

RUN set -eux; \
    chown -R susan:susan /home/susan/ruby_app; \
    chmod 0644 /home/susan/ruby_app/main.rb /home/susan/ruby_app/views/*.erb /home/susan/ruby_app/public/css/*.css; \
    chown root:mail /var/mail/susan; chmod 0640 /var/mail/susan; \
    chown susan:susan /home/susan/user.txt; chmod 0640 /home/susan/user.txt; \
    chown root:root /root/root.txt; chmod 0600 /root/root.txt; \
    chmod 0755 /usr/local/bin/perfection-entrypoint /usr/local/bin/perfection-healthcheck /usr/local/bin/perfection-seed-database; \
    /usr/local/bin/perfection-seed-database; \
    ssh-keygen -A; \
    ruby --version | grep -q 'ruby 3.0.'; \
    # Probe Sinatra's base module without triggering classic-mode server auto-run. \
    ruby -c /home/susan/ruby_app/main.rb; \
    ruby -e 'require "sinatra/base"; require "webrick"; puts "Sinatra/WEBrick dependencies loaded"'; \
    sshd -t; \
    passwd -S susan | awk '$2 == "P"'; \
    sshd -T -C user=susan,host=localhost,addr=127.0.0.1 | grep -qx 'passwordauthentication yes'; \
    sshd -T -C user=susan,host=localhost,addr=127.0.0.1 | grep -qx 'usepam yes'; \
    sshd -T -C user=susan,host=localhost,addr=127.0.0.1 | grep -qx 'allowusers susan'; \
    rm -f /etc/ssh/ssh_host_*; \
    sqlite3 /home/susan/Migration/pupilpath_credentials.db 'SELECT name FROM users' | grep -qx 'Susan Miller'; \
    nginx -t

WORKDIR /home/susan/ruby_app
EXPOSE 22 80
HEALTHCHECK --interval=15s --timeout=5s --start-period=45s --retries=8 \
  CMD ["/usr/local/bin/perfection-healthcheck"]
STOPSIGNAL SIGTERM
ENTRYPOINT ["/usr/bin/tini", "--", "/usr/local/bin/perfection-entrypoint"]
