FROM ubuntu:20.04@sha256:8feb4d8ca5354def3d8fce243717141ce31e2c428701f6682bd2fafe15388214 AS restic-build

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update \
    && apt-get install -y --no-install-recommends bzip2 ca-certificates curl \
    && rm -rf /var/lib/apt/lists/* \
    && curl -fsSL https://github.com/restic/restic/releases/download/v0.17.3/restic_0.17.3_linux_amd64.bz2 -o /tmp/restic.bz2 \
    && bunzip2 -c /tmp/restic.bz2 > /restic_0.17.3_linux_amd64 \
    && chmod 0755 /restic_0.17.3_linux_amd64 \
    && /restic_0.17.3_linux_amd64 version | grep -F 'restic 0.17.3'

FROM ubuntu:20.04@sha256:8feb4d8ca5354def3d8fce243717141ce31e2c428701f6682bd2fafe15388214

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    NPBACKUP_LOCALE=en-US

# Keep the official Focal archive sources from the pinned Ubuntu base image.
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
      ca-certificates \
      curl \
      openssh-server=1:8.2p1-4ubuntu0.13 \
      python3 \
      python3-pip \
      sqlite3 \
      sudo \
      tini \
    && rm -rf /var/lib/apt/lists/*

RUN python3 -m pip install --no-cache-dir \
      pip==24.3.1 setuptools==75.3.0 wheel==0.45.1

RUN groupadd --gid 1000 marco \
    && groupadd --gid 1001 app \
    && useradd --uid 1000 --gid marco --create-home --shell /bin/bash marco \
    && useradd --uid 1001 --gid app --create-home --home-dir /home/app --shell /bin/bash app \
    && printf '%s\n' 'marco:sweetangelbabylove' | chpasswd \
    && chmod 0750 /home/marco /home/app

COPY app/ /home/app/app/
COPY scripts/ /opt/codeparttwo/
COPY config/npbackup.conf /opt/codeparttwo/npbackup.conf
COPY flags/web.txt /opt/codeparttwo/web.flag
COPY flags/user.txt /opt/codeparttwo/user.flag
COPY flags/root.txt /opt/codeparttwo/root.flag
COPY --from=restic-build /restic_0.17.3_linux_amd64 /opt/restic_0.17.3_linux_amd64

RUN python3 -m pip install --no-cache-dir \
      -r /home/app/app/requirements.txt \
      gunicorn==20.0.4 \
      npbackup==3.0.1 \
    && install -o root -g root -m 0755 /opt/codeparttwo/npbackup-cli /usr/local/bin/npbackup-cli \
    && RESTIC_DIR="$(python3 -c 'from npbackup.core.restic_source_binary import RESTIC_SOURCE_FILES_DIR; print(RESTIC_SOURCE_FILES_DIR)')" \
    && mkdir -p "$RESTIC_DIR" \
    && install -o root -g root -m 0755 /opt/restic_0.17.3_linux_amd64 "$RESTIC_DIR/restic_0.17.3_linux_amd64" \
    && "$RESTIC_DIR/restic_0.17.3_linux_amd64" version | grep -F 'restic 0.17.3' \
    && npbackup-cli -V | grep -F 'npbackup 3.0.1' \
    && npbackup-cli -V | grep -F '2025032101' \
    && mkdir -p /usr/share/doc/npbackup \
    && curl -fsSL https://raw.githubusercontent.com/netinvent/npbackup/9bf5d82dac286e5c5940088bba336dd525071e90/LICENSE -o /usr/share/doc/npbackup/LICENSE \
    && curl -fsSL https://raw.githubusercontent.com/restic/restic/v0.17.3/LICENSE -o /usr/share/doc/npbackup/RESTIC-LICENSE \
    && python3 /opt/codeparttwo/build_source_zip.py \
    && mkdir -p /home/app/app/instance /var/log /var/lib/npbackup/repo /run/sshd \
    && chown -R app:app /home/app/app \
    && runuser -u app -- sh -c 'cd /home/app/app && python3 /opt/codeparttwo/seed_db.py' \
    && install -o root -g app -m 0640 /opt/codeparttwo/web.flag /home/app/app/instance/web.txt \
    && install -o marco -g marco -m 0600 /opt/codeparttwo/user.flag /home/marco/user.txt \
    && install -o root -g root -m 0600 /opt/codeparttwo/root.flag /root/root.txt \
    && chown -R root:root /var/lib/npbackup \
    && chmod 0700 /var/lib/npbackup /var/lib/npbackup/repo \
    && install -o root -g marco -m 0664 /opt/codeparttwo/npbackup.conf /home/marco/npbackup.conf \
    && npbackup-cli -c /home/marco/npbackup.conf --repo-name default --init \
    && npbackup-cli -c /home/marco/npbackup.conf --repo-name default --backup --force \
    && npbackup-cli -c /home/marco/npbackup.conf --repo-name default --snapshots \
    && chown root:marco /home/marco/npbackup.conf \
    && chmod 0664 /home/marco/npbackup.conf \
    && printf '%s\n' 'marco ALL=(ALL:ALL) NOPASSWD: /usr/local/bin/npbackup-cli' > /etc/sudoers.d/codeparttwo-npbackup \
    && chmod 0440 /etc/sudoers.d/codeparttwo-npbackup \
    && visudo -cf /etc/sudoers.d/codeparttwo-npbackup \
    && printf '\nPasswordAuthentication yes\nPermitRootLogin no\nUsePAM yes\n' >> /etc/ssh/sshd_config \
    && ssh-keygen -A >/dev/null 2>&1 \
    && /usr/sbin/sshd -t \
    && rm -f /opt/restic_0.17.3_linux_amd64 /opt/codeparttwo/web.flag /opt/codeparttwo/user.flag /opt/codeparttwo/root.flag \
    && rm -rf /var/lib/apt/lists/*

RUN install -o root -g root -m 0755 /opt/codeparttwo/entrypoint.sh /usr/local/sbin/codeparttwo-entrypoint \
    && chmod 0750 /home/app /home/app/app \
    && chown -R app:app /home/app/app \
    && chown root:app /home/app/app/instance/web.txt \
    && chmod 0640 /home/app/app/instance/web.txt \
    && chown root:marco /home/marco/npbackup.conf \
    && chmod 0664 /home/marco/npbackup.conf \
    && rm -rf /opt/codeparttwo

WORKDIR /home/app/app
EXPOSE 22 8000

HEALTHCHECK --interval=15s --timeout=5s --start-period=15s --retries=4 \
  CMD curl -fsS -o /dev/null http://127.0.0.1:8000/ || exit 1

ENTRYPOINT ["/usr/bin/tini", "--", "/usr/local/sbin/codeparttwo-entrypoint"]
