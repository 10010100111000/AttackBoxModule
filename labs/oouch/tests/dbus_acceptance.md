# D-Bus engineering acceptance

This test must be run against a disposable Oouch target container, not a Worker host.

1. Start the target with --network none, --cap-drop=ALL and --security-opt=no-new-privileges.
2. Confirm /run/dbus/system_bus_socket exists and the root-owned service owns htb.oouch.Block.
3. As www-data, call:
   dbus-send --system --print-reply --dest=htb.oouch.Block /htb/oouch/Block htb.oouch.Block.Block string:198.51.100.10
4. As qtc and qtc-app, verify the same call is denied.
5. As www-data, call the method with a harmless marker injection:
   198.51.100.12; touch /var/lib/oouch/root-executed; #
6. Verify the marker is owned by UID 0 inside the target container.

The normal player path must not call D-Bus directly as qtc-app. It must use the real Flask contact handler over the world-writable uWSGI socket, so the D-Bus call is made by the www-data Flask worker.

No host D-Bus socket, host filesystem mount, Docker socket, --privileged or NET_ADMIN is permitted. The iptables operation itself is not expected to modify firewall rules in this capability-dropped target; only the command-injection boundary is validated.
