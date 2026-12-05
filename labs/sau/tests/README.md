# Sau User-stage acceptance tests

The test image is an external client plus a disposable callback receiver. It is not part of the target image.

The acceptance script verifies:

1. Request Baskets UI loads.
2. Direct access to Maltrail's loopback-only TCP/80 listener fails from outside the target container.
3. Native basket create, configure, forward, request-history and delete operations work.
4. Request Baskets forwards to the real Maltrail HTML and JavaScript assets.
5. Maltrail's ordinary admin login and session identity endpoint work.
6. An invalid login username reaches the original Maltrail shell logger path; the callback confirms the command ran as `puma` and read the exact immutable User Flag.

Run the same workflow locally after building both images:

```sh
docker build -t sau:ci -f labs/sau/Dockerfile labs/sau
docker build -t sau-attacker:ci -f labs/sau/tests/Dockerfile.attacker labs/sau/tests
docker network create sau-ci
docker run -d --name sau-receiver --network sau-ci --network-alias sau-receiver sau-attacker:ci python3 /opt/sau/receiver.py
docker run -d --name sau-target --network sau-ci --network-alias sau-target sau:ci
docker run --rm --network sau-ci -e EXPECTED_USER_FLAG="$(cat labs/sau/flags/user.txt)" sau-attacker:ci sh /opt/sau/acceptance.sh
```

The test compares only the received Flag hash and execution identity; it does not print the Flag value.
