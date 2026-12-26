# stocker training lab: code/config layer on the frozen dependency base image.
# Dependencies live in Dockerfile.base, published to GHCR and pinned by digest;
# rebuilding this file never reinstalls packages from upstream.
FROM ghcr.io/10010100111000/stocker-base@sha256:152ca276ca0b3e7c61bd310734b1c610418bf0d43b5d10619fb01041019cc665 AS runtime
COPY dev/ /var/www/dev/
COPY public/ /var/www/stocker/public/
COPY config/nginx.conf /etc/nginx/sites-available/default
COPY config/sshd_config /etc/ssh/sshd_config
COPY scripts/ /usr/local/scripts/
COPY flags/ /opt/stocker/flags/
RUN chmod 700 /opt/stocker/flags /opt/stocker/flags/releases && chmod 600 /opt/stocker/flags/manifest.json /opt/stocker/flags/user.txt /opt/stocker/flags/root.txt /opt/stocker/flags/releases/1.0.0.json && chown -R www-data:www-data /var/www/dev /var/www/stocker && chmod 640 /var/www/dev/index.js && chmod 750 /usr/local/scripts && chmod 640 /usr/local/scripts/*.js && cp /opt/stocker/flags/user.txt /home/angoose/user.txt && chown angoose:angoose /home/angoose/user.txt && chmod 600 /home/angoose/user.txt && cp /opt/stocker/flags/root.txt /root/root.txt && chmod 600 /root/root.txt && visudo -cf /etc/sudoers.d/angoose && rm -f /etc/ssh/ssh_host_* && nginx -t && chmod -R a+rX /opt/puppeteer
COPY scripts/entrypoint.sh /usr/local/sbin/stocker-entrypoint
COPY scripts/healthcheck.sh /usr/local/sbin/stocker-healthcheck
RUN chmod 750 /usr/local/sbin/stocker-entrypoint /usr/local/sbin/stocker-healthcheck
EXPOSE 22 80
HEALTHCHECK --interval=10s --timeout=5s --start-period=35s --retries=6 CMD /usr/local/sbin/stocker-healthcheck
ENTRYPOINT ["/usr/local/sbin/stocker-entrypoint"]
