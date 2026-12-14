FROM python:3.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /opt/cve

RUN apt-get update \
 && apt-get install -y --no-install-recommends openssh-client ca-certificates git php-cli \
 && rm -rf /var/lib/apt/lists/* \
 && python -m pip install --no-cache-dir requests==2.32.3

# Pin the public PHAR gadget-chain generator and the known CVE-2021-3129 PoC.
RUN git clone https://github.com/ambionics/phpggc.git /opt/cve/phpggc \
 && git -C /opt/cve/phpggc checkout f8aebde3a1abb88b02042fd12a71b4c61d6cfe2c \
 && git clone https://github.com/nth347/CVE-2021-3129_exploit.git /tmp/cve-2021-3129 \
 && git -C /tmp/cve-2021-3129 checkout 806f54b206b0c583eb3c0707a2149e4f648ff61c \
 && cp /tmp/cve-2021-3129/exploit.py /opt/cve/exploit.py \
COPY patch_exploit.py /opt/cve/patch_exploit.py
RUN python /opt/cve/patch_exploit.py
 && rm -rf /tmp/cve-2021-3129 \
 && rm -rf /tmp/cve-2021-3129 \
 && php -r 'if (!in_array("phar", stream_get_wrappers(), true)) { exit(1); }'

COPY post_foothold_smoke.py /opt/post_foothold_smoke.py
COPY full_chain_e2e.py /opt/full_chain_e2e.py

ENTRYPOINT ["python"]
CMD ["/opt/post_foothold_smoke.py"]
