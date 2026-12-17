FROM python:3.12-alpine3.23
RUN apk add --no-cache chromium-headless-shell su-exec curl \
 && python3 -m pip install --no-cache-dir --break-system-packages --target=/opt/dom-xss/deps pyppeteer==2.0.0 \
 && addgroup -S domapp && adduser -S -D -G domapp -h /home/domapp domapp \
 && addgroup -S dombot && adduser -S -D -G dombot -h /home/dombot dombot \
 && mkdir -p /srv/dom-xss /opt/dom-xss/bot /opt/dom-xss/scripts /opt/dom-xss/private \
      /var/lib/dom-xss /run/dom-xss/queue /run/dom-xss/shared /run/dom-xss/profiles \
      /home/domapp /home/dombot \
 && chown domapp:domapp /home/domapp && chown dombot:dombot /home/dombot
WORKDIR /srv/dom-xss
COPY app/ /srv/dom-xss/
COPY bot/ /opt/dom-xss/bot/
COPY scripts/ /opt/dom-xss/scripts/
COPY flags/user.txt /opt/dom-xss/private/flag.txt
RUN chmod 0755 /opt/dom-xss/scripts/start.sh \
 && chown domapp:domapp /opt/dom-xss/private/flag.txt \
 && chmod 0600 /opt/dom-xss/private/flag.txt \
 && chown -R domapp:domapp /var/lib/dom-xss \
 && python3 -m py_compile /srv/dom-xss/server.py /opt/dom-xss/bot/review.py
ENV PYTHONPATH=/opt/dom-xss/deps \
    DOM_XSS_DATA_DIR=/var/lib/dom-xss \
    DOM_XSS_FLAG_FILE=/opt/dom-xss/private/flag.txt \
    DOM_XSS_QUEUE_DIR=/run/dom-xss/queue \
    DOM_XSS_SHARED_DIR=/run/dom-xss/shared \
    DOM_XSS_PROFILE_DIR=/run/dom-xss/profiles
EXPOSE 8080
HEALTHCHECK --interval=20s --timeout=5s --start-period=40s --retries=3 \
  CMD ["sh", "-c", "curl -fsS http://127.0.0.1:8080/healthz >/dev/null && test -n "$(find /run/dom-xss/profiles/bot.ready -mmin -2 2>/dev/null)""]
ENTRYPOINT ["/opt/dom-xss/scripts/start.sh"]
