#!/usr/bin/env python3
from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path

source = Path(sys.argv[1]).resolve()
destination = Path(sys.argv[2]).resolve()

if not (source / "index.html").is_file():
    raise SystemExit("Pinned CCTV website source is missing index.html")

if destination.exists():
    shutil.rmtree(destination)
destination.mkdir(parents=True, exist_ok=True)
for name in ("css", "js", "images", "fonts", "images_02"):
    origin = source / name
    if not origin.is_dir():
        raise SystemExit(f"Pinned CCTV website source is missing {name}/")
    shutil.copytree(origin, destination / name, dirs_exist_ok=True)

# These upstream brand assets are replaced by SecureVision text and its CCTV SVG favicon.
for unused in ("images/icon.webp", "images/logo.webp"):
    unused_path = destination / unused
    if unused_path.exists():
        unused_path.unlink()

page = (source / "index.html").read_text(encoding="utf-8")

if "Protection You Can Trust" not in page:
    raise SystemExit("Pinned upstream homepage hero content has changed")

def replace_required(old: str, new: str, label: str) -> None:
    global page
    if old not in page:
        raise SystemExit(f"Upstream template changed: missing {label}")
    page = page.replace(old, new)

replace_required(
    "<title>EYEFORTRESS CCTV-WALA</title>",
    "<title>SecureVision CCTV &amp; Security Solutions</title>",
    "page title",
)
page = page.replace('href="images/icon.webp"', 'href="images/svg-color/cctv.svg"')

page, logo_count = re.subn(
    r'<img class="logo-main" src="images/logo\.webp" alt="" >\s*'
    r'<img class="logo-scroll" src="images/logo\.webp" alt="" >\s*'
    r'<img class="logo-mobile" src="images/logo\.webp" alt="" >',
    '<span class="logo logo-main">SecureVision</span>\n'
    '<span class="logo logo-scroll">SecureVision</span>\n'
    '<span class="logo logo-mobile">SecureVision</span>',
    page,
)
if logo_count != 1:
    raise SystemExit(f"Expected one upstream header logo, found {logo_count}")

page = re.sub(
    r'<img src="images/logo\.webp" class="w-150px" alt=""\s*/?>',
    '<h4 class="text-white mb-0">SecureVision</h4>',
    page,
)

page = page.replace(
    "Get 50% discount for new CCTV installation | GST Number: 06AAICE6770C1ZP",
    "SecureVision | 24/7 CCTV monitoring and security solutions",
)
page = re.sub(
    r'href="https://wa\.me/918178067038\?text=[^"]+" target="_blank"',
    'href="tel:+15555554567"',
    page,
)
page = page.replace("Call us: +91 8178067038", "Call us: +1 (555) 555-4567")
page = page.replace("Message us: support@eyefortress.com", "Message us: info@cctv.ttp")
page = re.sub("eyefortress", "SecureVision", page, flags=re.IGNORECASE)
page = re.sub("CCTV-WALA", "CCTV &amp; Security Solutions", page, flags=re.IGNORECASE)
page = page.replace("support@SecureVision.com", "info@cctv.ttp")
page = page.replace("+91 8178067038", "+1 (555) 555-4567")
page = page.replace("8178067038", "15555554567")
page = page.replace(
    "Ashoka Complex, Sector 51, Samaspur, Gurgaon, Haryana – 122003.",
    "603 Honey Pot Lane, Suite 125, Metropolis.",
)
page = page.replace("Deepak Sharma", "Security Operations Team")
page = re.sub(r"Founder &amp;\s*CEO", "Monitoring Operations", page)

for index, name in enumerate(
    (
        "Raju<span> Sharma</span>",
        "Sanket Chhabra",
        "Ranjeet Singh",
        "Salman Khan",
        "Vaibhav Singh",
        "Vishal Mishra",
        "Mohit Chauhan",
        "Sourav Singh",
    ),
    start=1,
):
    page = page.replace(name, f"Client {index:02d}")

page = page.replace("Book a Free Quote", "Staff Login")
page = page.replace("Get a Free Quote", "Staff Login")
page = page.replace('href="Book-a-Free-Quote.html"', 'href="/zm/"')
page = re.sub(
    r"<span>Phone Number</span>\s*<h4>Call \+1 \(555\) 555-4567</h4>",
    "<span>Email Address</span>\n<h4>info@cctv.ttp</h4>",
    page,
)
page = page.replace("icofont-phone-circle", "icofont-envelope")
page = page.replace("Free Estimation", "Contact Us")
page = re.sub(
    r"Copyright 2025 - SecureVision\s*\| developed by <a[^>]*> Ravi Kant</a>",
    "Copyright 2026 - SecureVision CCTV &amp; Security Solutions. All rights reserved.",
    page,
)

menu_start = page.find('<ul id="mainmenu">')
if menu_start < 0:
    raise SystemExit("Upstream main navigation was not found")
depth = 0
menu_end = -1
for match in re.finditer(r"</?ul\b[^>]*>", page[menu_start:], flags=re.IGNORECASE):
    depth += 1 if match.group(0).lower().startswith("<ul") else -1
    if depth == 0:
        menu_end = menu_start + match.end()
        break
if menu_end < 0:
    raise SystemExit("Could not locate the end of the upstream main navigation")

menu = """<ul id="mainmenu">
    <li><a class="menu-item" href="#top">Home</a></li>
    <li><a class="menu-item" href="#services">Services</a></li>
    <li><a class="menu-item" href="#about">About</a></li>
    <li><a class="menu-item" href="#projects">Projects</a></li>
    <li><a class="menu-item" href="#faq">FAQ</a></li>
    <li><a class="menu-item" href="#contact">Contact</a></li>
</ul>"""
page = page[:menu_start] + menu + page[menu_end:]

def map_link(match: re.Match[str]) -> str:
    value = match.group(1)
    if value == "index.html":
        target = "#top"
    elif value == "Book-a-Free-Quote.html":
        target = "/zm/"
    elif value in ("contact.html", "apply.html", "coming-soon.html"):
        target = "#contact"
    elif value == "projects.html":
        target = "#projects"
    elif value.startswith("blog"):
        target = "#about"
    elif value.endswith(".html"):
        target = "#services"
    elif value.startswith(("https://", "http://")):
        target = "#contact"
    else:
        target = value
    return f'href="{target}"'

page = re.sub(r'href="([^"]+)"', map_link, page)

def add_section_id(marker: str, section_id: str) -> None:
    global page
    position = page.lower().find(marker.lower())
    if position < 0:
        raise SystemExit(f"Upstream page is missing section marker: {marker}")
    start = page.rfind("<section", 0, position)
    end = page.find(">", start)
    if start < 0 or end < 0:
        raise SystemExit(f"Could not locate section wrapper for {section_id}")
    opening = page[start : end + 1]
    if not re.search(r"\sid=", opening):
        page = page[:end] + f' id="{section_id}"' + page[end:]

add_section_id("Professional CCTV Installation and Security Services", "services")
add_section_id(
    "At SecureVision, we specialize in providing top-tier CCTV surveillance solutions",
    "about",
)
add_section_id("Latest Projects", "projects")
add_section_id("Any Questions", "faq")
if "<footer>" not in page:
    raise SystemExit("Upstream footer wrapper was not found")
page = page.replace("<footer>", '<footer id="contact">', 1)

for token in (
    "eyefortress",
    "8178067038",
    "support@eyefortress.com",
    "Ashoka Complex",
    "ravikant7257",
    "Ravi Kant",
):
    if token.lower() in page.lower():
        raise SystemExit(f"Original company identity remains in page: {token}")
for token in ('href="/zm/"', "info@cctv.ttp", 'id="services"', 'id="contact"'):
    if token not in page:
        raise SystemExit(f"SecureVision page adaptation is missing: {token}")

(destination / "index.html").write_text(page, encoding="utf-8")

for relative, replacements in (
    ("css/style.css", (("#ff4200", "#FFD337"), ("#F86E4E", "#FFD337"))),
    ("css/coloring.css", (("#fa6a2e", "#FFD337"),)),
    ("css/colors/scheme-01.css", (("#ED1D24", "#FFD337"), ("237, 29, 36", "255, 211, 55"))),
):
    path = destination / relative
    css = path.read_text(encoding="utf-8")
    for old, new in replacements:
        css = re.sub(re.escape(old), new, css, flags=re.IGNORECASE)
    path.write_text(css, encoding="utf-8")

print("SecureVision: upstream CCTV template imported and minimally adapted")
