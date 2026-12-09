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



PAGE_COPY = {
    "index.html": [
        "Seasonal ingredients, thoughtful cooking and warm hospitality make every visit feel special.",
        "A relaxed dining room, a menu guided by the market and a team ready to welcome you.",
        "Join us for a quick lunch, a long dinner or something worth celebrating.",
        "A good meal is the work of many hands. Our kitchen team brings care and curiosity to every service.",
        "From careful preparation to the final plate, we keep the experience warm, considered and uncomplicated.",
        "Browse a menu shaped by seasonal produce, familiar favourites and dishes worth discovering.",
        "Stories from our kitchen, the market and the people behind every meal.",
    ],
    "about.html": [
        "Yummy is a neighbourhood restaurant built around seasonal ingredients, thoughtful cooking and warm hospitality."
    ],
    "menu-classic.html": [
        "Our menu follows the market, with familiar favourites and a few new dishes to discover each season."
    ],
    "reservation.html": [
        "Choose a date, time and party size, then send your reservation request. Our team will review the details."
    ],
    "blog.html": [
        "Stories from our kitchen, the market and the people behind each meal."
    ],
    "blog-details.html": [
        "Notes from the kitchen on seasonal ingredients, thoughtful preparation and the people who make each service special."
    ],
    "contact.html": [
        "For reservations, dietary questions or a private gathering, send a note to the Yummy team."
    ],
}


def replace_placeholder_paragraphs(html, replacements, filename):
    values = iter(replacements)
    used = 0

    def replace(match):
        nonlocal used
        if re.search(r"Lorem ipsum|Animi fugit", match.group(2), re.IGNORECASE):
            try:
                value = next(values)
            except StopIteration as exc:
                raise RuntimeError(f"Unexpected placeholder paragraph in {filename}") from exc
            used += 1
            return match.group(1) + value + match.group(3)
        return match.group(0)

    html = re.sub(r"(<p\b[^>]*>)([\s\S]*?)(</p>)", replace, html, flags=re.IGNORECASE)
    try:
        next(values)
    except StopIteration:
        return html
    raise RuntimeError(f"Placeholder paragraph count changed in {filename}; replaced {used}")


def replace_tag_markers(html, tag, marker, replacements, description):
    values = iter(replacements)
    used = 0
    pattern = rf"(<{tag}\b[^>]*>)([\s\S]*?)(</{tag}>)"

    def replace(match):
        nonlocal used
        if marker.lower() in match.group(2).lower():
            try:
                value = next(values)
            except StopIteration as exc:
                raise RuntimeError(f"Unexpected extra {description}") from exc
            used += 1
            return match.group(1) + value + match.group(3)
        return match.group(0)

    html = re.sub(pattern, replace, html, flags=re.IGNORECASE)
    if used != len(replacements):
        raise RuntimeError(f"Expected {len(replacements)} {description}; replaced {used}")
    return html


def replace_class_sequence(html, tag, class_name, replacements, description):
    values = iter(replacements)
    used = 0
    pattern = rf'(<{tag}\b[^>]*class="[^"]*\b{re.escape(class_name)}\b[^"]*"[^>]*>)([\s\S]*?)(</{tag}>)'

    def replace(match):
        nonlocal used
        try:
            value = next(values)
        except StopIteration as exc:
            raise RuntimeError(f"Unexpected extra {description}") from exc
        used += 1
        return match.group(1) + value + match.group(3)

    html = re.sub(pattern, replace, html, flags=re.IGNORECASE)
    if used != len(replacements):
        raise RuntimeError(f"Expected {len(replacements)} {description}; replaced {used}")
    return html


def rewrite_blog_cards(html, filename):
    if filename == "index.html":
        titles = [
            "The market sets the menu",
            "The craft behind our house pasta",
            "A table made for sharing",
        ]
        descriptions = [
            "A look at the seasonal produce shaping the dishes on our menu.",
            "Why we keep the technique simple and let the ingredients speak.",
            "The small details that make a relaxed dinner worth lingering over.",
        ]
        dates = ["Jun 18, 2026", "Jun 11, 2026", "Jun 04, 2026"]
    else:
        titles = [
            "The market sets the menu",
            "The craft behind our house pasta",
            "A table made for sharing",
            "A slower kind of lunch",
            "The people behind the produce",
            "Small details, thoughtful service",
        ]
        descriptions = [
            "A look at the seasonal produce shaping the dishes on our menu.",
            "Why we keep the technique simple and let the ingredients speak.",
            "The small details that make a relaxed dinner worth lingering over.",
            "A few reasons to give lunch the same care as dinner.",
            "The growers and makers who help our kitchen stay connected to the seasons.",
            "Good hospitality is built from small, consistent gestures.",
        ]
        dates = ["Jun 18, 2026", "Jun 11, 2026", "Jun 04, 2026", "May 28, 2026", "May 21, 2026", "May 14, 2026"]

    html = replace_tag_markers(html, "h5", "Lorem ipsum dolor sit amet.", titles, "blog card titles")
    html = replace_tag_markers(html, "p", "Some quick example text", descriptions, "blog card descriptions")
    return replace_tag_markers(html, "span", "Dec 22, 2030", dates, "blog card dates")


def rewrite_blog_detail(html):
    article_body = """<header>
    <div class="writer" data-aos="fade-up" data-aos-delay="200">
        <span><i class="bi bi-calendar-date"></i>June 18, 2026</span>
        <span><i class="bi bi-person ml-8"></i>Yummy Kitchen</span>
    </div>
    <h1 data-aos="fade-up" data-aos-delay="300">The market sets the menu</h1>
</header>
<section data-aos="fade-up" data-aos-delay="400">
    <p>At Yummy, the menu starts with what is in season. We plan around ingredients at their best, then build dishes that are generous, balanced and easy to enjoy.</p>
    <p>That means the menu keeps evolving. Some favourites return when the produce is right; other plates appear for a short time and make room for what comes next.</p>
</section>
<img class="img-fluid my-4" src="/static/dinepro/images/image15.webp" alt="A seasonal dish from the Yummy kitchen" data-aos="fade-up">
<section data-aos="fade-up">
    <h2>Ingredients chosen at their best</h2>
    <p>We look for produce from growers and makers who care about quality and provenance. The kitchen changes its approach with the season rather than forcing the same ingredients onto every menu.</p>
    <p>When an ingredient is good, it does not need much dressing up. We focus on careful preparation, clear flavours and portions made for the table.</p>
</section>
<section data-aos="fade-up">
    <h2>Cooking with a light touch</h2>
    <p>Our menu brings familiar combinations together with small seasonal changes. We taste, adjust and keep the balance in mind, from the first bite to the last.</p>
    <p>If you have an allergy or dietary preference, let us know when you book so the team can discuss what is suitable before your visit.</p>
</section>
<section data-aos="fade-up">
    <h2>A table for every occasion</h2>
    <p>Whether you are joining us for lunch, a weeknight dinner or a celebration, we want the details to feel simple. Use the reservation page to send your preferred date, time and party size.</p>
    <ol>
        <li data-aos="fade-up" data-aos-delay="100">Choose a date and time that suits your group.</li>
        <li data-aos="fade-up" data-aos-delay="150">Share any dietary requirements in your note.</li>
        <li data-aos="fade-up" data-aos-delay="200">Wait for the team to confirm the details.</li>
    </ol>
</section>"""
    html, count = re.subn(
        r"(<article\b[^>]*>)[\s\S]*?</article>",
        lambda match: match.group(1) + article_body + "</article>",
        html,
        count=1,
        flags=re.IGNORECASE,
    )
    if count != 1:
        raise RuntimeError("Expected one main blog article in blog-details.html")

    html = html.replace(
        'class="card-img-top" alt="..."',
        'class="card-img-top" alt="A seasonal dish from the Yummy kitchen"',
    )
    html = replace_class_sequence(
        html,
        "h4",
        "title",
        [
            "The market sets the menu",
            "The craft behind our house pasta",
            "A table made for sharing",
            "A slower kind of lunch",
            "The people behind the produce",
            "Small details, thoughtful service",
        ],
        "recent post titles",
    )
    return replace_class_sequence(
        html,
        "span",
        "badge-primary",
        ["Seasonal notes", "From the kitchen", "Dining guide", "At the table", "Our producers", "Hospitality"],
        "recent post categories",
    )


def rewrite_yummy_copy(html, filename):
    html = replace_placeholder_paragraphs(html, PAGE_COPY[filename], filename)

    if filename in ("index.html", "about.html"):
        html = re.sub(
            r"A Journey of Culinary Craftsmanship[\s\S]*?meal after meal\.",
            "Yummy is a neighbourhood restaurant built around a simple idea: good food should feel generous, seasonal and welcoming. Our menu changes with the market and the people who grow, prepare and share each ingredient. Whether you are joining us for a quick lunch or a long dinner, we want every visit to feel easy and memorable.",
            html,
            flags=re.IGNORECASE,
        )
        html = re.sub(
            r"The Finest Ingredients, Handpicked for You[\s\S]*?meal after meal\.",
            "We work with growers and producers who care about the quality and provenance of what they make. In the kitchen, we keep the approach thoughtful and unfussy: let good ingredients speak, balance familiar flavours with a little curiosity, and make each plate with care.",
            html,
            flags=re.IGNORECASE,
        )

    if filename == "index.html":
        html = re.sub(
            r"<h4\b[^>]*>[\s\S]*?Two Decades of Culinary Mastery[\s\S]*?Since 2005\.[\s\S]*?</h4>",
            "<h4>Seasonal cooking, thoughtfully prepared and shared.</h4>",
            html,
            flags=re.IGNORECASE,
        )
        html = html.replace("Meet Our Pro Chefs", "Meet the Kitchen Team")
        team = [
            ("Mara Ellis", "Head Chef"),
            ("Jonah Reed", "Sous Chef"),
            ("Priya Shah", "Pastry Chef"),
            ("Theo Martin", "Kitchen Lead"),
        ]
        for name, role in team:
            html = html.replace("Andrew Russel", name, 1)
            html = html.replace("Assistant Chef", role, 1)

    if filename in ("index.html", "blog.html"):
        html = rewrite_blog_cards(html, filename)

    if filename == "blog-details.html":
        html = rewrite_blog_detail(html)

    html = html.replace("info@dinepro.com", "hello@yummy.trytopwn.test")
    html = html.replace("123 Gourmet Avenue", "14 Market Lane")
    html = html.replace("Culinary District, NY 10001", "Market Quarter")
    html = html.replace("+1 (555) 123-4567", "+1 (555) 010-0199")
    html = html.replace("PrettyCodes", "Yummy Restaurant")
    html = re.sub(r'<div class="social-links mt-3">[\s\S]*?</div>', "", html, flags=re.IGNORECASE)
    html = html.replace('alt="..."', 'alt=""')

    description = "Seasonal cooking, thoughtful hospitality and a table waiting for you."
    html = re.sub(
        r'<meta\s+name="description"[^>]*>',
        f'<meta name="description" content="{description}">',
        html,
        count=1,
        flags=re.IGNORECASE,
    )
    html = re.sub(
        r'<meta\s+property="og:title"[^>]*>',
        f'<meta property="og:title" content="Yummy | {TITLES[filename]}">',
        html,
        count=1,
        flags=re.IGNORECASE,
    )
    html = re.sub(
        r'<meta\s+property="og:description"[^>]*>',
        f'<meta property="og:description" content="{description}">',
        html,
        count=1,
        flags=re.IGNORECASE,
    )
    return html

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
    html = html.replace("DinePro", "Yummy")
    html = rewrite_yummy_copy(html, filename)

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

    forbidden = [
        "Lorem ipsum", "Some quick example", "DinePro", "PrettyCodes",
        "dinepro.com", "The Spice Circuit", "Gastronome Reviews",
        "The Flavor Map", "John Doe", "Andrew Russel", "Assistant Chef",
        "Dec 22, 2030", "123 Gourmet Avenue", "StanleyWP",
    ]
    for generated in templates.glob("*.html"):
        rendered = generated.read_text(encoding="utf-8")
        for marker in forbidden:
            if marker.lower() in rendered.lower():
                raise SystemExit(f"Unreplaced Yummy template content: {marker} in {generated.name}")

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
