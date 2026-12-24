# Container-local Root stage

The original TwoMillion machine used CVE-2023-0386 in the host OverlayFS kernel. That kernel is shared by Docker containers, so this Lab uses a different local privilege-escalation path to keep the target boundary inside the container.

The image includes the public Xion / KAIST Hacking Lab PoC for CVE-2023-4911 (Looney Tunables), built against the pinned Ubuntu 22.04 glibc userspace. The prepared runner and patched libc are under /opt/looney and are owned by the local admin account.

After obtaining the admin shell, inspect the local mail and glibc version, then review the source and run the prepared PoC from its working directory. The PoC requires the target's SUID /usr/bin/su and a vulnerable glibc dynamic loader.

This is a deliberate Docker adaptation. It is not the original HTB kernel exploit and must not be described as such.
