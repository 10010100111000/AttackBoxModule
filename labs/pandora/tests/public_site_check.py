#!/usr/bin/env python3
"""Static checks for the Pandora public landing page; no browser or network required."""

from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1] / "public"
INDEX = ROOT / "index.html"
REQUIRED_SECTIONS = {"home", "services", "about", "approach", "faq", "contact"}
FORBIDDEN_TEXT = (
    "lorem ipsum",
    "purchase now",
    "our pricing plans",
    "testimonials",
    "trusted and used by",
    "uideck",
    "graygrids",
    "ayroui",
    "ecommerce-html",
    "javascript:void",
)

class PageAudit(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = []
        self.fragments = []
        self.local_assets = []
        self.images_without_alt = []
        self.forms = 0
        self.title_parts = []
        self.in_title = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "title":
            self.in_title = True
        if tag == "form":
            self.forms += 1
        if tag == "img" and "alt" not in attrs:
            self.images_without_alt.append(attrs.get("src", "<unknown>"))
        for attr in ("href", "src"):
            value = attrs.get(attr)
            if not value:
                continue
            if value.startswith("#"):
                self.fragments.append(value[1:])
                continue
            parsed = urlsplit(value)
            if parsed.scheme in ("mailto", "tel", "https", "http"):
                continue
            if parsed.scheme or value.startswith("//"):
                raise AssertionError("Unexpected URL scheme: " + value)
            if parsed.path:
                self.local_assets.append(parsed.path)

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.title_parts.append(data)

page = INDEX.read_text(encoding="utf-8")
lower = page.lower()
for phrase in FORBIDDEN_TEXT:
    if phrase in lower:
        raise AssertionError("Template residue found: " + phrase)

audit = PageAudit()
audit.feed(page)
if len(audit.ids) != len(set(audit.ids)):
    raise AssertionError("Duplicate HTML id attributes found")
missing_sections = REQUIRED_SECTIONS.difference(audit.ids)
if missing_sections:
    raise AssertionError("Missing page sections: " + ", ".join(sorted(missing_sections)))
missing_fragments = set(audit.fragments).difference(audit.ids)
if missing_fragments:
    raise AssertionError("Broken in-page links: " + ", ".join(sorted(missing_fragments)))
if audit.forms:
    raise AssertionError("A contact form exists without a backing submission endpoint")
if audit.images_without_alt:
    raise AssertionError("Images missing alt attributes: " + ", ".join(audit.images_without_alt))

missing_assets = []
for asset in audit.local_assets:
    candidate = (ROOT / asset).resolve()
    if not candidate.is_relative_to(ROOT.resolve()):
        raise AssertionError("Asset path escapes public root: " + asset)
    if not candidate.is_file():
        missing_assets.append(asset)
if missing_assets:
    raise AssertionError("Missing local assets: " + ", ".join(sorted(set(missing_assets))))

title = "".join(audit.title_parts).lower()
if "play" not in title or "panda.ttp" not in title:
    raise AssertionError("Page title does not identify PLAY and Panda.TTP")

for css_file in (ROOT / "assets" / "css").glob("*.css"):
    css_text = css_file.read_text(encoding="utf-8", errors="replace").lower()
    if "fonts.googleapis.com" in css_text or "fonts.gstatic.com" in css_text:
        raise AssertionError("External font dependency remains in " + str(css_file.relative_to(ROOT)))

if not (ROOT / "assets/images/logo/logo-2.svg").is_file():
    raise AssertionError("Sticky-header logo asset is missing")

print("PASS: PLAY public landing page, anchors, local assets, accessibility labels and offline stylesheet checks")
