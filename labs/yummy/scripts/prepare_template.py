#!/usr/bin/env python3
from pathlib import Path
import re
import shutil
import sys


PAGES = {
    "index.html": "index.html",
    "about.html": "about.html",
    "menu-classic.html": "menu-classic.html",
    "reservation.html": "reservation.html",
    "blog.html": "blog.html",
    "blog-details.html": "blog-details.html",
    "contact.html": "contact.html",
}

TITLES = {
    "index.html": "Restaurant",
    "about.html": "Our Story",
    "menu-classic.html": "Menu",
    "reservation.html": "Reservations",
    "blog.html": "Journal",
    "blog-details.html": "Journal",
    "contact.html": "Contact",
}

LINKS = {
    "index.html": "/",
    "home-image.html": "/",
    "home-video.html": "/",
    "about.html": "/about",
    "menu-classic.html": "/menu",
    "menu-showcase.html": "/menu",
    "reservation.html": "/reservation",
    "blog.html": "/blog",
    "blog-details.html": "/blog/story",
    "gallery.html": "/menu#gallery",
    "our-chefs.html": "/about#team",
    "testimonials.html": "/about#reviews",
    "faq.html": "/contact#faq",
    "terms-and-conditions.html": "/contact#terms",
    "privacy-policy.html": "/contact#privacy",
    "contact.html": "/contact",
}

NAV = """
<nav class="navbar navbar-expand-lg fixed-top custom-navbar">
  <div class="container">
    <a class="navbar-brand yummy-brand" href="/">YUMMY<span>.</span></a>
    <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#yummyNavbar" aria-controls="yummyNavbar" aria-expanded="false" aria-label="Toggle navigation">
      <span class="navbar-toggler-icon"></span>
    </button>
    <div class="collapse navbar-collapse" id="yummyNavbar">
      <ul class="navbar-nav mx-auto">
        <li class="nav-item"><a class="nav-link" href="/">Home</a></li>
        <li class="nav-item"><a class="nav-link" href="/about">Our Story</a></li>
        <li class="nav-item"><a class="nav-link" href="/menu">Menu</a></li>
        <li class="nav-item"><a class="nav-link" href="/reservation">Reservations</a></li>
        <li class="nav-item"><a class="nav-link" href="/blog">Journal</a></li>
        <li class="nav-item"><a class="nav-link" href="/contact">Contact</a></li>
      </ul>
      <div class="d-flex align-items-center gap-2">
        {% if current_user or is_admin %}
          <a class="btn btn-outline-light btn-sm" href="/dashboard">My account</a>
          <a class="btn btn-light btn-sm" href="/logout">Sign out</a>
        {% else %}
          <a class="btn btn-outline-light btn-sm" href="/login">Sign in</a>
          <a class="btn btn-light btn-sm" href="/register">Join us</a>
        {% endif %}
      </div>
    </div>
  </div>
</nav>
"""

FLASHES = """
<div class="container yummy-flashes">
  {% with messages = get_flashed_messages(with_categories=true) %}
    {% if messages %}
      {% for category, message in messages %}
        <div class="alert {{ 'alert-danger' if category == 'error' else 'alert-success' }} alert-dismissible fade show" role="alert">
          {{ message }}
          <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
        </div>
      {% endfor %}
    {% endif %}
  {% endwith %}
</div>
"""

COMMENTS = """
<section class="yummy-comments">
  <h3>Guest notes</h3>
  {% if comments %}
    {% for comment in comments %}
      <article class="yummy-comment">
        <strong>{{ comment.name }}</strong>
        <time>{{ comment.created_at }}</time>
        <p>{{ comment.comment }}</p>
      </article>
    {% endfor %}
  {% else %}
    <p class="text-muted">Be the first to leave a note.</p>
  {% endif %}
</section>
"""

COMMENT_FORM = """
<form action="/blog/comment" method="post" class="yummy-comment-form">
  <div class="row g-3">
    <div class="col-md-6"><label class="form-label" for="comment-name">Name</label><input class="form-control" id="comment-name" name="name" required></div>
    <div class="col-md-6"><label class="form-label" for="comment-email">Email</label><input class="form-control" id="comment-email" name="email" type="email" required></div>
    <div class="col-12"><label class="form-label" for="comment-message">Comment</label><textarea class="form-control" id="comment-message" name="message" rows="4" required></textarea></div>
    <div class="col-12"><button class="btn btn-yummy" type="submit">Post comment</button></div>
  </div>
</form>
"""

FOOTER = """
<footer class="site-footer">
  <div class="container">
    <div class="row align-items-center gy-3">
      <div class="col-md-6">
        <a class="footer-brand" href="/">YUMMY<span>.</span></a>
        <p class="mb-0">Seasonal cooking, thoughtful hospitality and a table waiting for you.</p>
      </div>
      <div class="col-md-6 text-md-end">
        <a href="/menu">Menu</a>
        <a href="/reservation">Reservations</a>
        <a href="/contact">Contact</a>
        <span class="footer-copy">© Yummy Restaurant</span>
      </div>
    </div>
  </div>
</footer>
"""


def get_attribute(tag, attribute):
    match = re.search(
        rf"""{attribute}\s*=\s*["']([^"']+)["']""",
        tag,
        re.IGNORECASE,
    )
    return match.group(1).strip().lower() if match else ""


def patch_form(html, action, field_map):
    html = re.sub(
        r"""<form\b[^>]*>""",
        f'<form action="{action}" method="post">',
        html,
        count=1,
        flags=re.IGNORECASE,
    )

    def input_rewrite(match):
        tag = match.group(0)
        label = ""
        for attribute in ("placeholder", "id", "name", "aria-label"):
            label = get_attribute(tag, attribute)
            if label:
                break
        name = field_map.get(label)
        if not name:
            return tag

        tag = re.sub(r"""\sname=["'][^"']*["']""", "", tag, flags=re.IGNORECASE)
        tag = tag[:-1] + f' name="{name}">'
        if name == "date":
            tag = re.sub(r"""type=["'][^"']+["']""", 'type="date"', tag, count=1, flags=re.IGNORECASE)
        elif name == "time":
            tag = re.sub(r"""type=["'][^"']+["']""", 'type="time"', tag, count=1, flags=re.IGNORECASE)
        elif name == "phone":
            tag = re.sub(r"""type=["'][^"']+["']""", 'type="tel"', tag, count=1, flags=re.IGNORECASE)
        elif name == "people":
            tag = re.sub(r"""type=["'][^"']+["']""", 'type="number"', tag, count=1, flags=re.IGNORECASE)
            if "min=" not in tag:
                tag = tag[:-1] + ' min="1" max="20">'
        return tag

    def select_rewrite(match):
        tag = match.group(0)
        label = ""
        for attribute in ("id", "name", "aria-label"):
            label = get_attribute(tag, attribute)
            if label:
                break
        name = field_map.get(label)
        if name and not re.search(r"""\sname=""", tag, re.IGNORECASE):
            tag = tag[:-1] + f' name="{name}">'
        return tag

    def textarea_rewrite(match):
        tag = match.group(0)
        tag = re.sub(r"""\sname=["'][^"']*["']""", "", tag, flags=re.IGNORECASE)
        return tag[:-1] + ' name="message">'

    html = re.sub(r"""<input\b[^>]*>""", input_rewrite, html, flags=re.IGNORECASE)
    html = re.sub(r"""<select\b[^>]*>""", select_rewrite, html, flags=re.IGNORECASE)
    html = re.sub(r"""<textarea\b[^>]*>""", textarea_rewrite, html, count=1, flags=re.IGNORECASE)
    return html


def rewrite_page(source, filename):
    html = (source / filename).read_text(encoding="utf-8")

    html = re.sub(
        r"""<link[^>]+href=["']https://cdn\.jsdelivr\.net/npm/bootstrap@5\.3\.8/dist/css/bootstrap\.min\.css["'][^>]*>""",
        '<link rel="stylesheet" href="/static/vendor/bootstrap/bootstrap.min.css">',
        html,
        flags=re.IGNORECASE,
    )
    html = re.sub(
        r"""<link[^>]+href=["']https://cdn\.jsdelivr\.net/npm/bootstrap-icons@1\.11\.3/font/bootstrap-icons\.min\.css["'][^>]*>""",
        '<link rel="stylesheet" href="/static/vendor/bootstrap-icons/bootstrap-icons.min.css">',
        html,
        flags=re.IGNORECASE,
    )
    html = re.sub(
        r"""<link[^>]+href=["']https://unpkg\.com/aos@2\.3\.1/dist/aos\.css["'][^>]*>""",
        "",
        html,
        flags=re.IGNORECASE,
    )
    html = re.sub(
        r"""<script[^>]+src=["']https://cdn\.jsdelivr\.net/npm/bootstrap@5\.3\.8/dist/js/bootstrap\.bundle\.min\.js["'][^>]*></script>""",
        '<script src="/static/vendor/bootstrap/bootstrap.bundle.min.js"></script>',
        html,
        flags=re.IGNORECASE,
    )
    html = re.sub(
        r"""<script[^>]+src=["']https://unpkg\.com/aos@2\.3\.1/dist/aos\.js["'][^>]*></script>""",
        "",
        html,
        flags=re.IGNORECASE,
    )

    html = html.replace("./assets/css/style.css", "/static/dinepro/css/style.css")
    html = html.replace("assets/css/style.css", "/static/dinepro/css/style.css")
    html = html.replace("assets/js/app.js", "/static/dinepro/js/app.js")
    html = html.replace("./assets/images/", "/static/dinepro/images/")
    html = html.replace("assets/images/", "/static/dinepro/images/")

    for old, new in LINKS.items():
        html = html.replace(f'href="{old}"', f'href="{new}"')
        html = html.replace(f'href="./{old}"', f'href="{new}"')
        html = html.replace(f"href='{old}'", f"href='{new}'")
        html = html.replace(f"href='./{old}'", f"href='{new}'")

    html = re.sub(r"""<link[^>]+rel=["']canonical["'][^>]*>""", "", html, flags=re.IGNORECASE)
    html = re.sub(r"""<meta[^>]+name=["']author["'][^>]*>""", '<meta name="author" content="Yummy Restaurant">', html, flags=re.IGNORECASE)
    html = re.sub(r"<title>.*?</title>", f"<title>Yummy | {TITLES[filename]}</title>", html, count=1, flags=re.IGNORECASE)
    html = re.sub(r"DinePro", "Yummy", html, flags=re.IGNORECASE)

    html = re.sub(r"""<nav\b[^>]*>.*?</nav>""", NAV, html, count=1, flags=re.IGNORECASE | re.DOTALL)
    html = html.replace(NAV, NAV + FLASHES)
    html = re.sub(r"""<footer\b[^>]*>.*?</footer>""", FOOTER, html, count=1, flags=re.IGNORECASE | re.DOTALL)
    html = html.replace("</head>", '  <link rel="stylesheet" href="/static/yummy.css">\n</head>')

    booking_fields = {
        "name": "name",
        "your name": "name",
        "full name": "name",
        "phone": "phone",
        "phone number": "phone",
        "email": "email",
        "your email": "email",
        "email address": "email",
        "date": "date",
        "reservation date": "date",
        "time": "time",
        "reservation time": "time",
        "party size": "people",
        "number of guests": "people",
        "no. of guests": "people",
        "guests": "people",
        "people": "people",
        "persons": "people",
    }
    if filename in ("index.html", "reservation.html", "menu-classic.html"):
        html = patch_form(html, "/book", booking_fields)
    elif filename == "contact.html":
        html = patch_form(
            html,
            "/contact",
            {
                "name": "name",
                "your name": "name",
                "email": "email",
                "your email": "email",
                "phone": "phone",
                "phone number": "phone",
            },
        )
    elif filename == "blog-details.html":
        html = patch_form(
            html,
            "/blog/comment",
            {
                "name": "name",
                "your name": "name",
                "email": "email",
                "your email": "email",
            },
        )
        html = html.replace(
            '<form action="/blog/comment" method="post">',
            COMMENTS + '<form action="/blog/comment" method="post">',
        )
        if 'action="/blog/comment"' not in html:
            html = html.replace(FOOTER, COMMENTS + COMMENT_FORM + FOOTER)

    return html


def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: prepare_template.py SOURCE_DIR DEST_DIR")
    source = Path(sys.argv[1])
    dest = Path(sys.argv[2])
    templates = dest / "templates"
    static = dest / "static" / "dinepro"
    templates.mkdir(parents=True, exist_ok=True)
    (static / "css").mkdir(parents=True, exist_ok=True)
    (static / "js").mkdir(parents=True, exist_ok=True)

    for filename in PAGES:
        (templates / filename).write_text(
            rewrite_page(source, filename),
            encoding="utf-8",
        )

    css = (source / "assets/css/style.css").read_text(encoding="utf-8")
    css = re.sub(
        r"""@import\s+url\(["']https://fonts\.googleapis\.com/[^"']+["']\);?""",
        "",
        css,
        flags=re.IGNORECASE,
    )
    (static / "css/style.css").write_text(css, encoding="utf-8")

    js = (source / "assets/js/app.js").read_text(encoding="utf-8")
    js = re.sub(r"// Initialize AOS Animation.*$", "", js, flags=re.DOTALL)
    (static / "js/app.js").write_text(js, encoding="utf-8")

    images_source = source / "assets/images"
    images_dest = static / "images"
    shutil.copytree(images_source, images_dest, dirs_exist_ok=True)

    licence = source / "LICENCE"
    if not licence.exists():
        licence = source / "LICENSE"
    if licence.exists():
        (dest / "DINEPRO-LICENCE.txt").write_text(
            licence.read_text(encoding="utf-8"),
            encoding="utf-8",
        )


if __name__ == "__main__":
    main()
