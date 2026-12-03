#!/usr/bin/env python3
"""Minimal original Django ORM exception path, based on Vulhub's CVE-2017-12794 app.py.
No fake XSS template or payload-inspection shortcuts: DEBUG's genuine error page is the sink.
"""
import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", __name__)
import sys
import json
import secrets
from html import escape as html_escape
import pathlib
import urllib.parse
from django.conf.urls import url
from django.http import HttpResponse
from django.core.management import execute_from_command_line

SECRET_KEY = pathlib.Path("/run/django/django-secret").read_text(encoding="utf-8").strip()
DEBUG = True
ALLOWED_HOSTS = ["*"]
ROOT_URLCONF = __name__
INSTALLED_APPS = ["django.contrib.sessions", "xss"]
MIDDLEWARE_CLASSES = ["django.contrib.sessions.middleware.SessionMiddleware"]
DATABASES = {"default": {"ENGINE": "django.db.backends.postgresql_psycopg2", "NAME": "lab", "USER": "postgres", "HOST": "127.0.0.1", "PORT": "5432"}}
TEMPLATES = [{"BACKEND": "django.template.backends.django.DjangoTemplates", "DIRS": []}]
USE_I18N = False

def registry_page(title, content, status=200):
    """Ordinary visitor-facing pages; never render a submitted handle as HTML."""
    shell = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>""" + html_escape(title) + """ | Harbor Registry</title>
<style>
:root{font:16px/1.55 system-ui,-apple-system,sans-serif;color:#243340;background:#f1f5f7}
*{box-sizing:border-box}body{margin:0}a{color:#156177}
.site-header{background:#173543;color:#fff}.site-header>div{max-width:1050px;margin:auto;display:flex;gap:26px;align-items:center;justify-content:space-between;flex-wrap:wrap;padding:17px 24px}
.site-header a{color:#e6f1f4;text-decoration:none}.site-header .brand{font-weight:750;letter-spacing:.035em}
.site-header nav{display:flex;flex-wrap:wrap;gap:20px;font-size:.89rem}
main{max-width:1050px;padding:34px 24px 60px;margin:auto}
.eyebrow{text-transform:uppercase;font-size:.75rem;letter-spacing:.15em;font-weight:750;color:#337b8d}
h1{font-size:clamp(2rem,4vw,3.3rem);letter-spacing:-.03em;line-height:1.15;margin:12px 0}
h2{margin:0 0 16px;font-size:1.4rem}.lead{color:#526571;max-width:650px}
.hero{padding:38px 0 45px}.grid{display:grid;grid-template-columns:1.15fr .85fr;gap:22px}
.panel,.profile-card{background:#fff;border:1px solid #dce5e8;border-radius:10px;padding:24px}
label{display:block;margin-bottom:10px;font-weight:650}
input{display:block;width:100%;border:1px solid #aebdc3;border-radius:6px;padding:12px;margin:8px 0 15px;font:inherit}
button,.button{display:inline-block;border:0;border-radius:6px;background:#155c70;color:#fff;text-decoration:none;padding:10px 19px;font-weight:650;cursor:pointer}
.button:hover,button:hover{background:#0b4153;color:#fff}
.stack{display:grid;gap:13px}.profiles{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.profile-card{text-decoration:none;display:block;color:#243340}.profile-card:hover{border-color:#77b0be}
.profile-card small{color:#667a84;display:block}.profile-card strong{overflow-wrap:anywhere;font-size:1.05rem}
.muted{color:#687b84}.site-footer{border-top:1px solid #dce5e8;max-width:1002px;margin:auto;padding:20px 0;color:#6a7c85;font-size:.85rem}
@media(max-width:700px){.grid,.profiles{grid-template-columns:1fr}.site-header>div{align-items:flex-start}}
</style></head><body>
<header class="site-header"><div><a class="brand" href="/">HARBOR REGISTRY</a>
<nav aria-label="Main navigation"><a href="/">Home</a><a href="/profiles/">Community profiles</a><a href="/editorial/">Editorial submissions</a></nav>
</div></header>
""" + content + """
<footer class="site-footer">Harbor Registry · Community member directory</footer>
</body></html>"""
    return HttpResponse(shell, status=status)


def profile_link(user):
    # The database is intentionally vulnerable only through Django's native
    # debug-page exception, not through the ordinary member directory.
    name = html_escape(user.username, quote=True)
    return ('<a class="profile-card" href="/profiles/{}/">'
            '<small>Community profile · #{}</small><strong>{}</strong></a>').format(
                user.pk, user.pk, name
            )


def home(request):
    from xss.models import User
    recent = list(User.objects.order_by('-id')[:3])
    highlights = ''.join(profile_link(u) for u in recent) if recent else (
        '<p class="muted">No profiles have been published yet. Join the community to get started.</p>'
    )
    body = """<main>
<section class="hero"><p class="eyebrow">HARBOR / COMMUNITY</p>
<h1>Meet the people behind the projects.</h1>
<p class="lead">A small, public home for member profiles, projects and community contributions.
Join the directory or explore recently registered members.</p></section>
<div class="grid">
<section class="panel"><p class="eyebrow">JOIN THE DIRECTORY</p>
<h2>Create your community profile</h2>
<p class="muted">Choose a public handle to share with the community.</p>
<form action="/create_user/" method="get">
<label for="username">Public handle</label>
<input id="username" name="username" maxlength="32" autocomplete="nickname"
placeholder="Your public name" required>
<button type="submit">Create profile</button>
</form></section>
<section class="panel"><p class="eyebrow">COMMUNITY ACTIVITY</p>
<h2>Recently published profiles</h2><div class="stack">""" + highlights + """
</div><p><a href="/profiles/">Browse all community profiles</a></p></section>
</div>
<section class="hero"><p class="eyebrow">EDITORIAL</p><h2>Share what your community is building</h2>
<p class="lead">Submit a public profile page for editorial review.</p>
<a class="button" href="/editorial/">Open editorial submissions</a></section>
</main>"""
    return registry_page("Home", body)


def profiles(request):
    from xss.models import User
    users = list(User.objects.order_by('-id')[:48])
    cards = ''.join(profile_link(u) for u in users) if users else (
        '<p class="muted">There are no public member profiles yet.</p>'
    )
    return registry_page("Community profiles", (
        '<main><p class="eyebrow">MEMBER DIRECTORY</p>'
        '<h1>Community profiles</h1>'
        '<p class="lead">Explore recently registered members in the Harbor community.</p>'
        '<div class="profiles">' + cards + '</div>'
        '<p><a href="/">Create a profile</a></p></main>'
    ))


def profile_detail(request, profile_id):
    from xss.models import User
    try:
        member = User.objects.get(pk=int(profile_id))
    except User.DoesNotExist:
        return registry_page("Profile unavailable", (
            '<main><h1>Profile unavailable</h1>'
            '<p>That profile could not be found.</p>'
            '<a href="/profiles/">Back to directory</a></main>'
        ), status=404)
    name = html_escape(member.username, quote=True)
    return registry_page("Member profile", (
        '<main><p class="eyebrow">PUBLIC MEMBER PROFILE</p>'
        '<div class="panel"><small class="muted">Harbor community member</small>'
        '<h1>' + name + '</h1>'
        '<p class="muted">Member record #' + str(member.pk) + '</p>'
        '<p>This public profile is listed in the Harbor community directory.</p>'
        '<a href="/profiles/">Back to community profiles</a></div></main>'
    ))


def user(request):
    # Intentionally preserves the upstream Vulhub trigger verbatim:
    # PostgreSQL IntegrityError contains the duplicate string, Django's
    # vulnerable technical 500 page renders that error unsafely.
    from xss.models import User
    User.objects.create(username=request.GET['username'])
    return registry_page("Profile created", (
        '<main><div class="panel"><p class="eyebrow">PROFILE CREATED</p>'
        '<h1>Registration received.</h1>'
        '<p>Your public profile is now part of the Harbor community.</p>'
        '<a class="button" href="/profiles/">Browse community profiles</a>'
        '</div></main>'
    ))


def editorial(request):
    """Ordinary public submission queue; vulnerability remains in upstream Django."""
    if request.method == "POST":
        url_text = request.POST.get("website", "")
        parts = urllib.parse.urlsplit(url_text)
        if len(url_text) > 4096 or parts.scheme not in ("http", "https") or not parts.netloc or not parts.path.startswith("/") or parts.path.startswith("//"):
            return HttpResponse("Invalid URL", status=400)
        queue = pathlib.Path("/run/django/reports")
        if len(list(queue.glob("*.json"))) >= 20:
            return HttpResponse("Review queue busy", status=429)
        ticket = secrets.token_hex(16)
        tmp = queue / ("." + ticket + ".tmp")
        tmp.write_text(json.dumps({"website": url_text}), encoding="utf-8")
        tmp.chmod(0o660)
        tmp.rename(queue / (ticket + ".json"))
        return HttpResponse("Editorial link queued.")
    return registry_page("Editorial submissions", (
        '<main><p class="eyebrow">EDITORIAL / COMMUNITY</p>'
        '<h1>Editorial submissions</h1>'
        '<p class="lead">Share a public profile or community project page with our editorial team.</p>'
        '<section class="panel"><h2>Submit a community link</h2>'
        '<p class="muted">Editors review submitted profile and project URLs.</p>'
        '<form method="post" action="/editorial/">'
        '<label for="website">Public website or profile URL</label>'
        '<input id="website" type="url" name="website" required '
        'placeholder="https://example.org/member/" maxlength="4096">'
        '<button type="submit">Send for editorial review</button></form>'
        '</section></main>'
    ))

def staff_login(request):
    if request.method == "POST":
        value = request.POST.get("password", "")
        expected = pathlib.Path("/run/django/admin-password").read_text(encoding="utf-8").strip()
        if secrets.compare_digest(value, expected):
            request.session["is_editor"] = True
            return HttpResponse("Editor access granted.")
        return HttpResponse("Invalid credentials", status=403)
    return HttpResponse('<!doctype html><html><body><h1>Editorial login</h1><form method="post"><input type="password" name="password"><button>Sign in</button></form></body></html>')

def staff_flag(request):
    if not request.session.get("is_editor"):
        return HttpResponse("Forbidden", status=403)
    response = HttpResponse(pathlib.Path("/run/django/editorial.flag").read_text(encoding="utf-8"), content_type="text/plain")
    response["Cache-Control"] = "no-store"
    return response

def health(request):
    from django.db import connection
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
        cursor.fetchone()
    return HttpResponse("ok")

urlpatterns = [
    url(r"^$", home),
    url(r"^create_user/$", user),
    url(r"^healthz$", health),
    url(r"^profiles/$", profiles),
    url(r"^profiles/(?P<profile_id>[0-9]+)/$", profile_detail),
    url(r"^editorial/$", editorial),
    url(r"^staff/login$", staff_login),
    url(r"^staff/flag$", staff_flag),
]

if __name__ == "__main__":
    execute_from_command_line(sys.argv)
