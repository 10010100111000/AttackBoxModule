FROM debian:12-slim
ARG DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 john gcc libc6-dev binutils curl ca-certificates && \
    rm -rf /var/lib/apt/lists/*
WORKDIR /work
COPY tests/player-chain-e2e-rootflag-fixed.py /work/player-chain-e2e.py
COPY tests/monitor-player-proof.c /work/monitor-proof.c
COPY tests/era-ci-wordlist.txt /work/era-ci-wordlist.txt
COPY tests/era-release.json /work/era-release.json
RUN gcc -static -O2 -Wall -Wextra -o /work/monitor-proof /work/monitor-proof.c && \
    test -x /work/monitor-proof
CMD ["python3", "/work/player-chain-e2e.py"]
