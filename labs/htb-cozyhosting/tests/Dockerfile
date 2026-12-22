FROM ubuntu:22.04
ENV DEBIAN_FRONTEND=noninteractive
ENV HOME=/tmp
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      ca-certificates openssh-client python3 python3-bcrypt sshpass \
 && rm -rf /var/lib/apt/lists/*
COPY e2e.py /opt/e2e.py
COPY wordlist.txt /opt/wordlist.txt
RUN chmod 0555 /opt/e2e.py /opt/wordlist.txt
USER 65534:65534
ENTRYPOINT ["python3", "/opt/e2e.py"]
