FROM debian:12-slim AS build
RUN apt-get update && apt-get install -y --no-install-recommends gcc libc6-dev libsystemd-dev pkg-config && rm -rf /var/lib/apt/lists/*
WORKDIR /src
COPY firewall-service.c .
RUN gcc -O2 -Wall -Wextra -Werror firewall-service.c -o /firewall-service $(pkg-config --cflags --libs libsystemd)

FROM debian:12-slim
RUN apt-get update && apt-get install -y --no-install-recommends dbus libsystemd0 systemd-sysv util-linux procps && rm -rf /var/lib/apt/lists/* \
 && install -d -o root -g root -m 0755 /var/lib/oouch-dbus-prototype \
 && install -d -o root -g root -m 0755 /run/dbus
COPY --from=build /firewall-service /usr/local/sbin/firewall-service
COPY dbus-system.conf /etc/dbus-1/system.conf
COPY com.ttp.Firewall.conf /etc/dbus-1/system.d/com.ttp.Firewall.conf
COPY entrypoint.sh /usr/local/sbin/oouch-dbus-entrypoint
COPY verify.sh /usr/local/sbin/oouch-dbus-verify
RUN chmod 0755 /usr/local/sbin/oouch-dbus-entrypoint /usr/local/sbin/oouch-dbus-verify
ENTRYPOINT ["/usr/local/sbin/oouch-dbus-entrypoint"]
