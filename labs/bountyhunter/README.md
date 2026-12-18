# BountyHunter — PHP XXE, SSH credential reuse and Skytrain eval

Independent reconstruction of the retired 2021 HTB BountyHunter. The original source and static assets were not released; routes, layout and behavior are reconstructed from public observations and writeups.

## Real components and trust boundaries

- Apache and PHP 8.3 FPM expose the Bounty Hunters portal and beta report form.
- The browser JavaScript serializes report fields as base64 XML and submits them to tracker_diRbPr00f314.php.
- The tracker uses genuine PHP SimpleXML/libxml with entity substitution enabled. PHP stream wrappers are available to external entities.
- The exposed db.php configuration contains the beta credential reused by the development SSH account.
- Native OpenSSH provides the development account. Its sudoers rule permits only the Skytrain ticketValidator.py script.
- The ticket validator uses Python eval on a ticket expression after a weak numeric check; sudo runs it as root.

## Challenge reuse

These three Challenges share this one Lab image and runtime:

- [BountyHunter](../../challenges/bountyhunter/BountyHunter.md): integrated XML foothold and Skytrain root path.
- [XML External Entity](../../challenges/bountyhunter-xml-external-entity/xml-external-entity.md): focused PHP XXE and development foothold.
- [Skytrain Ticket Validation](../../challenges/bountyhunter-skytrain-eval/skytrain-eval.md): focused sudo/Python eval privilege escalation.

All three Challenges start from the same public HTTP entry. The Skytrain-focused Root Challenge independently repeats the report-portal foothold and SSH credential recovery; it does not require the XML-focused Challenge to have been completed. They do not create separate Docker images or duplicate the PHP portal, SSH service or Skytrain validator.

## Fidelity and limitations

- The original private source was unavailable. The public portal flow and vulnerable parser behavior are reconstructed from public writeups.
- The beta database integration remains unfinished, consistent with the original public observations; no pretend database backend is added.
- Skytrain uses the actual Python eval behavior. The runtime Python version is Alpine's Python 3, not the original Ubuntu Python 3.8.
- The container uses Alpine 3.20, Apache, PHP 8.3 FPM, OpenSSH, sudo and Python.
- Do not expose the vulnerable HTTP/SSH services to the public Internet. Run each instance on a dedicated isolated internal bridge.

## Flags and release lifecycle

BountyHunter has two distinct Flags shared by three Challenges:

- User Flag: `/home/development/user.txt`; used by the integrated BountyHunter and focused XML External Entity Challenges.
- Root Flag: `/root/root.txt`; used by the integrated BountyHunter and focused Skytrain Ticket Validation Challenges.

CI generates a versioned pair, stores the immutable values in `flags/releases/<version>.json`, writes the two image seeds, and synchronizes the three Challenge answers. The Dockerfile bakes both seeds into the target image. The entrypoint only verifies their presence, ownership and permissions; it does not accept or inject runtime Flag environment variables. Re-running the generator with the same version reuses its manifest; a new release version generates a new pair.

## Player entry

The Apache configuration has a single HTTP virtual host on TCP/80. Players can start directly at `http://<靶机IP>:80/`; no hosts entry or pre-known hostname is required.

## Build

```sh
docker build -f labs/bountyhunter/Dockerfile -t ttp-bountyhunter:dev labs/bountyhunter
docker network create --internal bountyhunter-dev
docker run -d --name bountyhunter-target --network bountyhunter-dev \
  --memory 192m --cpus 1 --pids-limit 128 ttp-bountyhunter:dev
docker inspect -f '{{.State.Health.Status}}' bountyhunter-target
```

## Automated acceptance

The dedicated `.github/workflows/bountyhunter-e2e.yml` generates a CI-only versioned Flag pair, synchronizes all three Challenge answers, builds one target image containing both Flags, and tests the complete HTTP XXE → credential recovery → SSH → sudo Skytrain eval path against one clean target instance. The temporary attacker is separate and non-root; it is not a deliverable.

The Lab E2E is separate from Worker lifecycle, platform scheduling and backend grading. Only the BountyHunter target image is a deliverable.


## Public pages and desktop browser acceptance

The public surface contains the home page, the informational Portal page and the beta report form. The About and Contact links on the home page lead to their respective sections; Contact points users to the beta portal rather than presenting a non-functional message form. The Portal page links to the report form. The beta report form posts base64-encoded XML to the existing PHP SimpleXML tracker.

The home page uses a restrained, text-led layout with no invented team portraits, decorative dashboards or fake functionality. It is a reconstruction of the public-facing flow, not a claim of pixel-perfect source recovery. The beta portal remains explicitly unfinished and its database TODO remains visible through the existing public resource note.

The dedicated workflow runs `tests/browser_acceptance.py` in a temporary, non-root Playwright/Chromium container on the same isolated internal Docker network as the target, using a 1365×900 desktop viewport. It clicks the actual navigation links, follows the Portal-to-report path, submits a report containing XML-sensitive characters and UTF-8 text, and verifies the real server response. It saves desktop screenshots as a CI artifact. Mobile viewport testing is intentionally out of scope. The separate non-root attacker still runs the existing XXE → SSH → sudo eval acceptance against the same single target instance.
