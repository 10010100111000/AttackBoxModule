# MIT-licensed upstream invoice manager, pinned to an immutable commit.
FROM python:3.11-slim AS build
ARG SOURCE_SHA=0cf5d2dd7058d7a206e8aec4bb24919b133756c9
RUN apt-get update && apt-get install -y --no-install-recommends git ca-certificates && rm -rf /var/lib/apt/lists/*
RUN git clone --depth 1 https://github.com/KushagraJain17/Invoice-Management-System.git /opt/upstream \
    && cd /opt/upstream && test "$(git rev-parse HEAD)" = "$SOURCE_SHA" && rm -rf .git
RUN python -m venv /opt/venv && /opt/venv/bin/pip install --no-cache-dir -r /opt/upstream/requirements.txt gunicorn==21.2.0

FROM python:3.11-slim
ENV PATH=/opt/venv/bin:$PATH PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 FLASK_DEBUG=False
COPY --from=build /opt/venv /opt/venv
COPY --from=build /opt/upstream /opt/app
WORKDIR /opt/app
COPY config.py /opt/app/config.py
COPY scripts/patch_upstream.py /tmp/patch_upstream.py
RUN python /tmp/patch_upstream.py /opt/app/app.py && rm /tmp/patch_upstream.py
COPY patches/responsive.css /tmp/ledger-responsive.css
RUN cat /tmp/ledger-responsive.css >> /opt/app/static/css/style.css && rm /tmp/ledger-responsive.css
COPY scripts/seed.py /opt/app/seed.py
COPY flags /opt/app/flags
RUN groupadd -r ledger && useradd -r -g ledger -d /opt/app ledger \
    && mkdir -p /var/lib/ledger && chown ledger:ledger /var/lib/ledger \
    && chmod -R a+rX /opt/app
USER ledger
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s --start-period=25s --retries=3 \
  CMD python -c "import urllib.request; assert urllib.request.urlopen('http://127.0.0.1:8000/healthz',timeout=2).read()==b'ok'"
CMD ["sh", "-c", "python /opt/app/seed.py && exec gunicorn --workers 1 --threads 2 --bind 0.0.0.0:8000 --access-logfile - app:app"]
