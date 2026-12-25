FROM ubuntu:jammy-20261214.1@sha256:a0b716734eb8e9685ff19798fd8a66c14d38b58ecc58a297e15adf5e10af012d
ENV DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8 LC_ALL=C.UTF-8 TZ=UTC
ARG UBUNTU_SNAPSHOT=20261225T093200Z
COPY tests/attacker-packages.lock /tmp/attacker-packages.lock
RUN set -eux; \
    rm -f /etc/apt/sources.list.d/*.sources /etc/apt/sources.list.d/*.list; \
    printf 'deb [snapshot=%s] http://archive.ubuntu.com/ubuntu jammy main restricted universe multiverse\n' "$UBUNTU_SNAPSHOT" > /etc/apt/sources.list; \
    printf 'deb [snapshot=%s] http://archive.ubuntu.com/ubuntu jammy-updates main restricted universe multiverse\n' "$UBUNTU_SNAPSHOT" >> /etc/apt/sources.list; \
    printf 'deb [snapshot=%s] http://archive.ubuntu.com/ubuntu jammy-backports main restricted universe multiverse\n' "$UBUNTU_SNAPSHOT" >> /etc/apt/sources.list; \
    printf 'deb [snapshot=%s] http://security.ubuntu.com/ubuntu jammy-security main restricted universe multiverse\n' "$UBUNTU_SNAPSHOT" >> /etc/apt/sources.list; \
    dpkg --compare-versions "$(dpkg-query -W -f='${Version}' apt)" ge 2.4.11; \
    apt-get update -o Acquire::https::Verify-Peer=false; \
    apt-get install -o Acquire::https::Verify-Peer=false -y --no-install-recommends ca-certificates=20261130ubuntu0.22.04.1; \
    apt-get update; \
    xargs -r apt-get install -y --no-install-recommends < /tmp/attacker-packages.lock; \
    while IFS='=' read -r package expected; do \
      actual="$(dpkg-query -W -f='${Version}' "$package")"; \
      if [ "$actual" != "$expected" ]; then \
        printf 'Package version mismatch: %s expected %s got %s\n' "$package" "$expected" "$actual" >&2; \
        exit 1; \
      fi; \
    done < /tmp/attacker-packages.lock; \
    rm -f /tmp/attacker-packages.lock; \
    apt-get clean; \
    rm -rf /var/lib/apt/lists/*; \
    useradd -m -s /bin/bash sadm; \
    echo 'sadm:local-pass' | chpasswd
COPY tests/full_chain.py /opt/reset/full_chain.py
COPY flags/releases/1.0.0.json /opt/reset/flags.json
CMD ["python3", "/opt/reset/full_chain.py"]
