# Underpass

Original-era source is pinned to `lirantal/daloradius@2777cb880aa738d0efcc6d4c0b1d6483cdcede6a`, which actually declares daloRADIUS 2.2 beta. Single Linux Docker target serves native SNMP/UDP 161, Apache with actual operator PHP UI, MariaDB with upstream schemas, OpenSSH and sudo-permitted /usr/bin/mosh-server.

Two stage Flags are fixed at image-build time, not runtime. One release manifest synchronizes integrated and focused Challenge answers.

**Not yet verified:** Docker image build, operator authentication with PHP 8.1, UDP Mosh PTY, and service health must pass CI before PR can be merged. No Worker/Nuxt changes, no attacker container published.
