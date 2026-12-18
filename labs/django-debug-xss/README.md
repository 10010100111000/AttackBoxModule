# Harbor Registry — real Django 1.11.4 reflected XSS (CVE-2017-12794)

**Status: single-instance independent-attacker full-chain E2E passed.** Real Django 1.11.4 and PostgreSQL path verified. The attacker harness contains an optional `TEST_MODE=patched` negative-control branch, but the current full-chain workflow runs only the vulnerable 1.11.4 target; no patched-version CI pass is claimed. Worker deployment and platform grading are separate.

## Source fidelity

- Upstream Django: 1.11.4 is affected; 1.11.5 fixes the unsafe HTML rendering in technical 500 debug pages.
- Vulhub reproduction: https://github.com/vulhub/vulhub/tree/master/django/CVE-2017-12794
- Django advisory: https://www.djangoproject.com/weblog/2017/sep/05/security-releases/
- The real injection sink is **the unmodified vulnerable Django framework's error-page rendering**, not the custom web application.
- The app creates a genuine PostgreSQL unique-constraint exception on duplicate registration using `User.objects.create(username=request.GET['username'])`.
- Adaptation from Vulhub: the model's `max_length` increases from 32 to 512 for a realistic standalone proof-to-Flag JavaScript chain. The backend remains a native PostgreSQL unique constraint and Django's original debug page; **no artificial XSS echo endpoint or simulated traceback is used**.

## Challenge and writeup

The learner-facing Challenge is [Harbor Lights](../../challenges/harbor-registry/Harbor-Lights.md). It uses this one Lab image and one Web Flag. The discovery-led solution is in the existing [Challenge writeup](../../challenges/harbor-registry/writeup.md).

## Player experience

A public community registry provides profile registration and a separate editorial submissions page. Players enumerate pages, observe that usernames are unique, explore unexpected registration errors, and submit profile URLs for review. This is not a standalone alert-box proof.

### Ordinary registry pages

The first Web-fidelity pass found that the public home consisted of a single registration form, explicitly spotlighted the unique-handle constraint, and provided no way to browse actual member profiles. The website now exposes ordinary Home, Community Profiles and Editorial navigation. The home page renders recent members from the actual PostgreSQL/Django User model; /profiles/ lists registered members and /profiles/<numeric-id>/ displays a real member record with a proper missing-profile state. Successful registration displays a confirmation with a route to the directory. Member handles are HTML-escaped in all normal views, and the public registration form no longer advertises the backend unique-key implementation. No placeholder user cards, fake profile data, third-party frontend dependencies or new database tables are used.

The original User.objects.create() call, PostgreSQL unique constraint, native Django 1.11.4 technical-500 rendering, editorial queue, editor session, bot browser and Flag flow are unchanged. The independent network acceptance now checks ordinary registration, profile listing/details and HTML escaping before running the existing Django error/XSS path. No extra target container or Worker changes.


Targeted learning path:

1. Discover the normal registration functionality.
2. Register a handle; retry it and observe a genuine Django/PostgreSQL error.
3. Identify a framework-level reflected XSS in Django 1.11.4's technical 500 page.
4. Submit a crafted URL through the normal editorial workflow.
5. The in-container headless administrator browser logs into the native Django session and follows the submitted path.
6. The XSS executes in that authenticated browser, fetches the editorial-only Flag through a protected endpoint, and sends it to the player's listener on the same private training network.

The target image owns its editorial browser and review workflow. The external attacker is a normal network client and callback listener. Worker deployment and platform grading are outside this Lab CI scope.

## One-target-container layout

- Python 3.9 / Django 1.11.4: web application and original framework XSS.
- PostgreSQL (local, 127.0.0.1): genuine duplicate-key error.
- Chromium, launched in headless mode through Pyppeteer: editorial browser, as the separate unprivileged `reviewbot` user.
- Django's own database-backed session cookie: authenticated editor, not a hardcoded browser token.
- Only the baked seed file `/app/flags/user.txt` is copied into the target image; the release Manifest is not included. The seed directory and file are root-only (`0700` / `0600`) and are read by the root initialization process, which copies the Flag into `/run/django/editorial.flag` owned by the web application account (`0600`). The bot cannot read either file and obtains the Flag **only through the authenticated browser session**, never via filesystem access. The release Manifest, image seed and Challenge answer are synchronized by CI. Runtime Flag environment injection is not supported.
- Editor password and Django signing secret generated per instance and kept in access-controlled files, not static source constants.
- Queue stored under `/run/django/reports`, and a fresh browser profile used for each review. If Chromium aborts the first editor login navigation (`net::ERR_ABORTED`), the bot retries up to two additional times with fresh profiles, without repeating the already-authenticated review path. Other browser errors still fail visibly.

### CI stability note (2026-12-03)

An earlier full-chain CI attempt failed before editor authentication with Chromium `PageError: net::ERR_ABORTED` at `/staff/login`, although image build, database-backed exception and editorial queue checks passed. Only the pre-review login navigation is retried, with fresh browser sessions. The E2E callback deadline allows those bounded retries; vulnerable Django, Flag generation and Challenge answers are unchanged. Bashed and Photobomb failures from the same historical batch were caused by checkout of a deleted CI branch, not their target containers.
- Container reset destroys the PostgreSQL data, session database, review queue and Flag. No volumes are required.

**Threat model:** Headless Chromium is launched with `--no-sandbox` in default Docker CI because the container runtime does not provide the Chromium user-namespace sandbox. The browser runs as non-root; the entire target must remain unprivileged, without host mounts, Docker socket, or public vulnerable port. This is a known defense-in-depth tradeoff that the actual Worker deployment must review.

## Build and validation

```sh
docker build --build-arg DJANGO_VERSION=1.11.4 -t ttp-django-debug:dev labs/django-debug-xss
docker network create --internal django-lab
docker run -d --name django-target --network django-lab --memory 512m \
  --cpus 1 --pids-limit 256 ttp-django-debug:dev
```

Connect the player's AttackBox to the same instance-private network. The browser callback needs a reachable learner listener; the CI creates the short DNS alias `a` only within its disposable network. The production AttackBox callback hostname/address should come from the real lab network, not a hardcoded public endpoint.

### Dedicated single-instance E2E

The dedicated workflow builds the real target image and a separate non-root network attacker, then runs exactly one target on an internal-only Docker network. The attacker follows the normal registration -> duplicate PostgreSQL key -> Django technical 500 XSS -> editorial submission -> authenticated Chromium session -> protected Flag fetch -> callback path and asserts the exact versioned Flag.

The workflow also verifies same-version release idempotency, Manifest = image seed = Challenge answer, target health, and actual image/runtime resource measurements. The historical Django 1.11.5 patched-version negative control remains useful regression evidence; it is not a second target in the current full-chain acceptance run.

Worker deployment, network attachment in production and platform grading are separate from this Lab CI and are not release blockers for the repository-side implementation.
