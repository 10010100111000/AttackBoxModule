# Oouch D-Bus Prototype

Research-only Docker prototype for validating a private system D-Bus and a root-owned service inside one isolated target container.

## What it proves

- A real `dbus-daemon` system bus runs inside the target container.
- A root-owned C service owns `com.ttp.Firewall`.
- `www-data` is authorized to call its method over the system bus.
- The method intentionally concatenates untrusted input into a shell command, demonstrating the D-Bus-to-root command-execution boundary.
- The only side effect is a marker under `/var/lib/oouch-dbus-prototype`, inside this disposable container.

## Run

```sh
docker build -t oouch-dbus-prototype research/oouch-dbus-prototype
docker run --rm --name oouch-dbus-prototype oouch-dbus-prototype
```

The container runs its own system bus. No host D-Bus socket, host filesystem mount, Docker socket, `--privileged`, or `NET_ADMIN` capability is required.

The service deliberately contains a shell-injection flaw for a disposable local lab. It is not a firewall implementation and must never be exposed as a production service.

## Acceptance

The entrypoint starts the system bus and service. Run the following in a disposable test container:

```sh
docker exec oouch-dbus-prototype /usr/local/sbin/oouch-dbus-verify
```

This is an engineering acceptance test, not a player-side exploit test. The next gate is to compare the original Oouch D-Bus service contract and reproduce the same vulnerable method semantics without pretending that the container-local marker is the original iptables effect.
