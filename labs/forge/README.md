# HTB Forge - four-stage SSRF, FTP, SSH and Python PDB

**Status: four-stage implementation and full single-target E2E passed.** This is an independent reconstruction of the retired HTB machine's observable application and vulnerable behavior, not the original VM image.

## Normal gallery functionality

The first reconstruction accepted local images and remote URL imports but never listed any saved picture on the public gallery: the “Recently shared” section was empty placeholder copy, and successful uploads only displayed an opaque file link. The public homepage now discovers genuine stored picture files by inspecting their content signatures, lists the twelve latest uploads with working previews, and shows a normal empty-state link before anyone uploads. The uploaded confirmation displays an actual image preview, and saved pictures use the correct PNG/JPEG/GIF/WebP MIME type instead of forcing all files to JPEG. Non-image bytes are **still stored and retrievable via the original upload URL** so the vulnerable SSRF/FTP/SSH pathway is unchanged, but non-image imports are never advertised as gallery photographs. Independent acceptance tests a normal PNG upload and gallery before confirming all four original Flag stages.

## Player path and Flags

One target image backs five Challenges. The four Flags are deliberately separate so learners can stop after any stage:

1. **Internal Portal — SSRF Flag:** discover the public URL importer, bypass its input restriction through redirect handling, reach the localhost-only admin vhost and read the first Flag displayed in announcements.
2. **FTP File Read — FTP Flag:** use the admin portal's second URL importer and its real FTP handler to retrieve ftp.txt.
3. **SSH Foothold — User Flag:** retrieve the SSH private-key backup from the FTP chroot, authenticate to the real SSH service and read /home/user/user.txt.
4. **Remote Manage — Root Flag:** inspect sudo -l and /opt/remote-manage.py, trigger its exception path and use the real pdb.post_mortem debugger running as root.

The integrated Forge Challenge contains all four stages. Each focused Challenge has only the Flag for its own learning objective, starts from the target's initial state, and independently repeats the necessary discovery and access path. Completing another Challenge first is never required; completing Root is not required to finish the SSRF, FTP or SSH Challenge.

## Real components and source fidelity

- Debian 12 reconstruction; Flask 2.2.5, Werkzeug 2.2.3 and Requests 2.31.0.
- The public importer uses the real Requests HTTP client with its default redirect-following behavior. The denylist is applied to the submitted URL only; the redirect destination is not revalidated.
- The internal admin vhost is localhost-only and exposes announcements plus a second URL fetch endpoint.
- The admin importer uses Python's real urllib.request FTP handler. The public importer and internal admin importer intentionally have different scheme support.
- A real vsftpd service serves a dedicated FTP chroot at /home/user/ftp over loopback only. It contains ftp.txt and a copy of the SSH private key; the actual user.txt is outside the FTP chroot.
- A real OpenSSH server accepts the corresponding private key and exposes the user account.
- The root stage uses the actual Python pdb.post_mortem debugger in a sudo-authorized process. No fake command endpoint or simulated debugger is used.
- The original application source is not published as a complete repository. Route behavior and the remote-manage.py script are reconstructed from public source excerpts and independent writeups. Page styling is independently authored.

## Host routing

The public gallery is the first/default Apache VirtualHost and is reachable directly through the target IP on TCP/80; players do not need a `forge.test` hosts entry.

`admin.forge.test` is intentionally internal-only. The target container resolves it to loopback so the SSRF request reaches the local-only admin VirtualHost. Adding it to the player's hosts file is unnecessary and does not make it directly accessible.

## Flags and release lifecycle

- SSRF Flag: displayed on the internal announcements page.
- FTP Flag: /home/user/ftp/ftp.txt, readable through the FTP service.
- User Flag: /home/user/user.txt, owned by user and mode 0400; outside the FTP chroot.
- Root Flag: /root/root.txt, owned by root and mode 0600.

CI generates four distinct versioned Flags and synchronizes the release manifest, image seeds and all five Challenge answer mappings. The Dockerfile bakes the seeds into the image. There is no runtime Flag environment-variable injection or per-start randomization.

## Local run

~~~sh
docker build -t ttp-forge:local -f labs/forge/Dockerfile labs/forge
docker run -d --name forge-lab --memory 384m --cpus 1 --pids-limit 128 \
  -p 127.0.0.1:18080:80 -p 127.0.0.1:18022:22 ttp-forge:local
docker inspect forge-lab
~~~

Only the target image is a deliverable. The temporary non-root E2E client and redirector are not published. Worker deployment and platform grading are outside this repository-side acceptance.
