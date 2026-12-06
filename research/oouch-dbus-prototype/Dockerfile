FROM debian:12-slim AS build
RUN apt-get update && apt-get install -y --no-install-recommends gcc libc6-dev libsystemd-dev pkg-config && rm -rf /var/lib/apt/lists/*
WORKDIR /src
COPY firewall-service.c .
RUN gcc -O2 -Wall -Wextra -Werror firewall-service.c -o /oouch-dbus-service $(pkg-config --cflags --libs libsystemd)

FROM debian:12-slim
RUN apt-get update && apt-get install -y --no-install-recommends dbus dbus-bin iptables libsystemd0 procps util-linux && rm -rf /var/lib/apt/lists/* \
 && install -d -o root -g root -m 0755 /var/lib/oouch-dbus-prototype \
 && install -d -o root -g root -m 0755 /run/dbus \
 && sed '/<user>messagebus<\\/user>/d' /usr/share/dbus-1/system.conf > /etc/dbus-1/oouch-system.conf
COPY --from=build /oouch-dbus-service /usr/local/sbin/oouch-dbus-service
COPY htb.oouch.Block.conf /etc/dbus-1/system.d/htb.oouch.Block.conf
COPY entrypoint.sh /usr/local/sbin/oouch-dbus-entrypoint
COPY verify.sh /usr/local/sbin/oouch-dbus-verify
RUN chmod 0755 /usr/local/sbin/oouch-dbus-entrypoint /usr/local/sbin/oouch-dbus-verify
HEALTHCHECK --interval=5s --timeout=3s --start-period=3s --retries=10 CMD dbus-send --system --print-reply --dest=org.freedesktop.DBus /org/freedesktop/DBus org.freedesktop.DBus.ListNames 2>/dev/null | grep -q htb.oouch.Block
ENTRYPOINT ["/usr/local/sbin/oouch-dbus-entrypoint"]
