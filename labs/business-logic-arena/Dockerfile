FROM python:3.12-slim-bookworm AS builder
ENV VIRTUAL_ENV=/opt/venv
RUN python -m venv "$VIRTUAL_ENV"
ENV PATH="$VIRTUAL_ENV/bin:$PATH"
WORKDIR /build
COPY requirements.txt .
RUN pip install --no-cache-dir --disable-pip-version-check -r requirements.txt

FROM python:3.12-slim-bookworm AS runtime
ENV VIRTUAL_ENV=/opt/venv PATH=/opt/venv/bin:$PATH PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 ARENA_DATA_DIR=/var/lib/business-logic-arena
WORKDIR /opt/arena
RUN groupadd --system arena && useradd --system --gid arena --home-dir /opt/arena arena \
    && mkdir -p /var/lib/business-logic-arena \
    && chown arena:arena /var/lib/business-logic-arena
COPY --from=builder /opt/venv /opt/venv
COPY wsgi.py seed.py entrypoint.sh ./
COPY apps ./apps
COPY flags ./flags
RUN chmod 0555 /opt/arena/entrypoint.sh && chmod -R a+rX /opt/arena
USER arena
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s --start-period=20s --retries=5 \
  CMD python -c "import urllib.request; assert urllib.request.urlopen('http://127.0.0.1:8000/healthz',timeout=2).read()==b'ok'"
ENTRYPOINT ["/opt/arena/entrypoint.sh"]
