FROM php:7.4.22-cli-bullseye

ENV DEBIAN_FRONTEND=noninteractive
ARG PHPGGC_REF=f8aebde3a1abb88b02042fd12a71b4c61d6cfe2c
ARG LARAVEL_EXPLOIT_REF=17192998891621bf27df3a9bd0591ee2e45dc611

RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates curl python3 python3-requests openssh-client \
 && rm -rf /var/lib/apt/lists/*

RUN mkdir -p /opt/phpggc \
 && curl -fsSL "https://github.com/ambionics/phpggc/archive/${PHPGGC_REF}.tar.gz" \
    | tar -xz --strip-components=1 -C /opt/phpggc \
 && curl -fsSL "https://raw.githubusercontent.com/ambionics/laravel-exploits/${LARAVEL_EXPLOIT_REF}/laravel-ignition-rce.py" \
    -o /opt/laravel-ignition-rce.py \
 && chmod 0755 /opt/phpggc/phpggc /opt/laravel-ignition-rce.py

COPY tests/player_e2e.py /opt/player_e2e.py
ENTRYPOINT ["python3", "/opt/player_e2e.py"]
