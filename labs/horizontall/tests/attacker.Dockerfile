FROM python:3.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

RUN apt-get update \
 && apt-get install -y --no-install-recommends openssh-client ca-certificates \
 && rm -rf /var/lib/apt/lists/* \
 && python -m pip install --no-cache-dir --break-system-packages requests==2.32.3

COPY post_foothold_smoke.py /opt/post_foothold_smoke.py
ENTRYPOINT ["python", "/opt/post_foothold_smoke.py"]
