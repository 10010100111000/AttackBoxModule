FROM python:3.11-alpine3.22 AS build

RUN apk add --no-cache gcc musl-dev curl-dev
WORKDIR /build
COPY requirements.txt constraints.txt ./
RUN python -m pip install --no-cache-dir --prefix=/install --constraint=constraints.txt -r requirements.txt

FROM python:3.11-alpine3.22

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

RUN apk add --no-cache ca-certificates curl libcurl supervisor
WORKDIR /app

COPY --from=build /install /usr/local
COPY app.py /app/app.py
COPY templates/ /app/templates/
COPY static/ /app/static/
COPY flags/web.txt /app/flag.txt
COPY supervisord.conf /etc/supervisord.conf
RUN chmod 0444 /app/flag.txt

EXPOSE 1337
STOPSIGNAL SIGTERM
HEALTHCHECK --interval=20s --timeout=5s --start-period=20s --retries=3 \
    CMD curl -fsS http://127.0.0.1:1337/ >/dev/null || exit 1
CMD ["/usr/bin/supervisord", "-c", "/etc/supervisord.conf"]
