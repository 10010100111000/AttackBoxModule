# Oouch D-Bus Prototype

Research-only Docker prototype for the final Oouch privilege-escalation boundary.

## Original Oouch behavior

The original machine runs a root-owned dbus-server on the host. Its system-bus service is named htb.oouch.Block, object path /htb/oouch/Block, interface htb.oouch.Block, method Block(string). The consumer's Flask application runs as www-data in a container and sends the request's REMOTE_ADDR to that method when its contact-form filter detects suspicious input. The root service interpolates the supplied address into an iptables shell command.

Primary source: https://herolab.usd.de/hack-the-box-oouch-writeup/ (sections 4.1–4.5).

## What this prototype preserves

- A real dbus-daemon system bus.
- The original bus name, object path, interface and method signature.
- A real root-owned C D-Bus service.
- The www-data caller is explicitly allowed; unrelated users are denied access to this service.
- The real iptables command construction with intentionally unsafe shell interpolation.
- A marker-only injected command verifies execution as UID 0.

## D-Bus configuration

The image starts from Debian's standard system-bus configuration so that the normal system-bus authentication and built-in methods work. It removes only the configured messagebus UID drop, because this disposable prototype runs with all Linux capabilities dropped and the daemon must not require CAP_SETUID/CAP_SETGID. The service-specific policy in /etc/dbus-1/system.d restricts the htb.oouch.Block destination to www-data and root.

## Deliberate platform adaptation

The original service runs on the host and the Web container reaches the host system bus. TryToPwn's current Lab runtime must not expose the Worker host's D-Bus socket to a target. This prototype therefore runs both the system bus and root service inside the disposable target container. The resulting Root boundary is target-container UID 0, not Worker-host root.

The container is run with --network none, --cap-drop=ALL and no-new-privileges. Consequently the genuine iptables invocation cannot change firewall rules; this prototype validates the command-injection boundary only. The injected marker is written inside the disposable container. No host socket, host filesystem mount, Docker socket, --privileged or NET_ADMIN is used.

This is an explicit reconstruction deviation, not a claim that the original host-level firewall effect has been reproduced.

## Build and run

    docker build -t oouch-dbus-prototype -f research/oouch-dbus-prototype/Dockerfile research/oouch-dbus-prototype
    docker run -d --rm --name oouch-dbus-prototype --network none --cap-drop=ALL --security-opt=no-new-privileges oouch-dbus-prototype
    docker exec oouch-dbus-prototype /usr/local/sbin/oouch-dbus-verify

## Acceptance

The GitHub Actions workflow tests both caller identities with docker exec --user, so the container itself does not need SETUID/SETGID capabilities:

1. www-data calls the original Block(string) method with a normal address.
2. nobody is denied by the system-bus policy.
3. www-data calls the same method with a shell metacharacter in the address.
4. The root-owned service creates a marker file, and CI verifies its owner is UID 0.

This is engineering acceptance, not a player-side Oouch E2E and not proof of host compromise.
