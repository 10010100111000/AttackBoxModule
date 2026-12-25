FROM ubuntu:22.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends python3 python3-pexpect rsh-client ca-certificates && rm -rf /var/lib/apt/lists/* && useradd -m -s /bin/bash sadm && echo 'sadm:local-pass' | chpasswd
