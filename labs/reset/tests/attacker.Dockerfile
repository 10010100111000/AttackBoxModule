FROM ubuntu:22.04
ENV DEBIAN_FRONTEND=noninteractive
RUN if [ -f /etc/apt/sources.list.d/ubuntu.sources ]; then \
      sed -i 's/^Components: .*/Components: main restricted universe multiverse/' /etc/apt/sources.list.d/ubuntu.sources; \
    elif [ -f /etc/apt/sources.list ]; then \
      sed -i 's/ main$/ main universe/' /etc/apt/sources.list; \
    fi && \
    apt-get update && \
    apt-get install -y --no-install-recommends python3 python3-pexpect rsh-redone-client curl ca-certificates && \
    rm -rf /var/lib/apt/lists/* && \
    useradd -m -s /bin/bash sadm && \
    echo 'sadm:local-pass' | chpasswd
COPY tests/full_chain.py /opt/reset/full_chain.py
COPY flags/releases/1.0.0.json /opt/reset/flags.json
CMD ["python3", "/opt/reset/full_chain.py"]
