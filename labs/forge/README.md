# HTB Forge - SSRF redirect, FTP and Python PDB

**Status: implementation in progress; dedicated E2E pending.** This is an independent reconstruction of the retired HTB machine's observable application and vulnerable behavior, not the original VM image.

## Player path

1. Enumerate the public gallery and discover the image URL import feature.
2. Inspect how the public URL importer validates its input and follows HTTP redirects.
3. Discover the internal-only admin virtual host through vhost enumeration.
4. Use a controlled HTTP redirect to reach the admin vhost through the public importer.
5. Read the admin announcements and discover the internal FTP service credentials and second URL-import endpoint.
6. Chain the admin importer with its real FTP URL handler to retrieve /home/user/.ssh/id_rsa and the User Flag.
7. Use the recovered private key to SSH as user.
8. Inspect sudo -l and /opt/remote-manage.py. Its exception handler calls pdb.post_mortem() while running as root.
9. Trigger the menu input conversion exception and use the root debugger to retrieve the Root Flag.

## Real components and source fidelity

- Debian 12 reconstruction; Flask 2.2.5, Werkzeug 2.2.3 and Requests 2.31.0.
- The public importer uses the real Requests HTTP client with its default redirect-following behavior. The denylist is applied to the submitted URL only; the redirect destination is not revalidated.
- The admin importer uses Python's real urllib.request FTP handler. The public importer and internal admin importer intentionally have different scheme support.
- A real vsftpd service serves the user home directory over loopback only.
- A real OpenSSH server accepts the private key recovered through FTP.
- The root stage uses the actual Python pdb.post_mortem() debugger in a sudo-authorized process. No fake command endpoint or simulated debugger is used.
- The original application source is not published as a complete repository. Route behavior and the remote-manage.py script are reconstructed from public source excerpts and independent writeups. Page styling is independently authored.

## Challenge reuse

Three Challenges share one target image:
- Forge: integrated User and Root path.
- Redirect and FTP: focused SSRF redirect/blacklist bypass and internal FTP file retrieval; ends at User Flag.
- Remote Manage: focused sudo/Python debugger privilege escalation; requires the user SSH foothold and ends at Root Flag.

The two focused Challenges reuse the corresponding Flag from the integrated Challenge. They do not create additional target instances.

## Host mapping

The player must add the target instance address to the AttackBox hosts file:

~~~text
TARGET_IP forge.test admin.forge.test
~~~

Replace TARGET_IP with the target instance IP. The admin.forge.test virtual host is intentionally internal-only; adding it to the player's hosts file does not make it directly accessible. The SSRF originates from the target itself.

## Flags and release lifecycle

- User Flag: /home/user/user.txt, owned by user, mode 0400.
- Root Flag: /root/root.txt, owned by root, mode 0600.

CI generates two distinct versioned Flags and synchronizes the release manifest, image seeds and all three Challenge answers. The Dockerfile bakes the seeds into the image. There is no runtime Flag environment-variable injection or per-start randomization.

## Local run

~~~sh
docker build -t ttp-forge:local -f labs/forge/Dockerfile labs/forge
docker run -d --name forge-lab --memory 384m --cpus 1 --pids-limit 128 \
  -p 127.0.0.1:18080:80 -p 127.0.0.1:18022:22 ttp-forge:local
docker inspect forge-lab
~~~

Only the target image is a deliverable. The temporary non-root E2E client and redirector are not published. Worker deployment and platform grading are outside this repository-side acceptance.
