#!/usr/bin/env python3
"""Prepare the pinned HTML Codex eLEARNING template for the PermX static vhost."""
from __future__ import annotations

from pathlib import Path

from bs4 import BeautifulSoup, NavigableString

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "marketing"
LEGAL_LINKS = {
    "Privacy Policy",
    "Terms & Condition",
    "FAQs & Help",
    "Cookies",
    "Help",
    "FQAs",
}
TEXT_REPLACEMENTS = {
    "Your Site Name": "PermX",
    "123 Street, New York, USA": "PermX Online Campus",
    "+012 345 67890": "Online support",
    "info@example.com": "admin@permx.test",
}


def replace_anchor_with_span(anchor, soup, label: str | None = None):
    span = soup.new_tag("span")
    for attr in ("class", "title", "aria-label"):
        if anchor.has_attr(attr):
            span[attr] = anchor[attr]
    if label is not None:
        span.append(label)
    else:
        for child in list(anchor.contents):
            span.append(child.extract())
    anchor.replace_with(span)


def replace_anchor_label(anchor, label: str) -> None:
    icons = [icon.extract() for icon in anchor.find_all("i")]
    anchor.clear()
    anchor.append(label)
    for icon in icons:
        anchor.append(" ")
        anchor.append(icon)


def page_target(anchor, label: str) -> str | None:
    if label in {"Join Now", "Explore Courses", "View Course", "Read More", "Learn More"}:
        return "courses.html"
    if label in {"About Us", "About"}:
        return "about.html"
    if label in {"Contact Us", "Contact"}:
        return "contact.html"
    if label in {"Home", "Your Site Name", "PermX", "eLEARNING"}:
        return "index.html"
    if label == "Courses":
        return "courses.html"
    return None


def disable_form(form, soup) -> None:
    form["onsubmit"] = "return false;"
    for field in form.find_all(["input", "textarea", "select"]):
        if field.get("type") not in {"hidden", "button", "submit"}:
            field["disabled"] = "disabled"
    button = form.find("button") or form.find("input", attrs={"type": "submit"})
    if button:
        button["type"] = "button"
        button["disabled"] = "disabled"
        if button.name == "input":
            button["value"] = "Unavailable in this environment"
        else:
            button.clear()
            button.append("Unavailable in this environment")


def prepare_page(path: Path) -> None:
    soup = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
    if soup.title:
        soup.title.string = "PermX | E-Learning"

    for brand in soup.select("a.navbar-brand"):
        heading = brand.find(["h1", "h2", "h3"])
        if heading:
            heading.clear()
            heading.append("PermX")

    for anchor in list(soup.find_all("a")):
        label = anchor.get_text(" ", strip=True)
        href = (anchor.get("href") or "").strip()
        classes = anchor.get("class", [])

        if label in LEGAL_LINKS or label == "404 Page" or href == "404.html":
            parent = anchor.find_parent("li")
            (parent or anchor).decompose()
            continue

        if href == "https://htmlcodex.com/contact-form":
            replace_anchor_with_span(anchor, soup, "Contact form not connected")
            continue

        if "btn-social" in classes or "btn-sm-square" in classes:
            if not href or href == "#":
                anchor.decompose()
                continue

        if href.startswith("mailto:"):
            if "info@example.com" in href:
                anchor["href"] = href.replace("info@example.com", "admin@permx.test")
            continue

        if not href or href == "#":
            # Keep the Bootstrap dropdown toggle and the working back-to-top control.
            if anchor.get("data-bs-toggle") == "dropdown":
                continue
            if "back-to-top" in classes:
                continue

            target = page_target(anchor, label)
            if target:
                anchor["href"] = target
                if label in {"Join Now", "Read More", "Learn More", "View Course"}:
                    replace_anchor_label(anchor, "Explore courses")
                elif label == "Your Site Name":
                    replace_anchor_label(anchor, "PermX")
                continue

            if not label:
                anchor.decompose()
            else:
                replace_anchor_with_span(anchor, soup)
            continue

    for node in list(soup.find_all(string=True)):
        if not isinstance(node, NavigableString):
            continue
        value = str(node)
        updated = value
        for old, new in TEXT_REPLACEMENTS.items():
            updated = updated.replace(old, new)
        if updated != value:
            node.replace_with(updated)

    # These template forms have no working server-side destination or named fields.
    # Keep the page layout, but make the unavailable action explicit and inert.
    for form in soup.find_all("form"):
        disable_form(form, soup)

    if path.name == "contact.html":
        for paragraph in soup.find_all("p"):
            if "The contact form is currently inactive." in paragraph.get_text(" ", strip=True):
                paragraph.clear()
                paragraph.append(
                    "The contact form is not connected in this training environment. "
                    "Use the listed campus contact details instead."
                )
        iframe = soup.find("iframe", src=lambda value: value and "google.com/maps" in value)
        if iframe:
            card = soup.new_tag(
                "div",
                attrs={
                    "class": (
                        "position-relative rounded w-100 h-100 d-flex "
                        "align-items-center justify-content-center bg-light"
                    )
                },
            )
            message = soup.new_tag("p", attrs={"class": "mb-0 text-center p-4"})
            message.string = "PermX Online Campus"
            card.append(message)
            iframe.replace_with(card)

    path.write_text(str(soup), encoding="utf-8")


def verify_local_links(pages: list[Path]) -> None:
    for path in pages:
        soup = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
        for anchor in soup.find_all("a", href=True):
            href = anchor["href"].strip()
            if not href or href.startswith(
                ("#", "http://", "https://", "mailto:", "tel:", "javascript:")
            ):
                continue
            target_path = href.split("?", 1)[0].split("#", 1)[0]
            target = (SITE / target_path).resolve()
            if not target.exists():
                raise SystemExit(f"{path.name}: broken local link {href}")


def main() -> None:
    if not SITE.is_dir():
        raise SystemExit(f"missing marketing template directory: {SITE}")
    pages = sorted(SITE.glob("*.html"))
    if not pages:
        raise SystemExit("no marketing HTML pages found")

    for path in pages:
        prepare_page(path)
    verify_local_links(pages)

    required_pages = {
        "index.html",
        "about.html",
        "courses.html",
        "contact.html",
        "team.html",
        "testimonial.html",
        "404.html",
    }
    present_pages = {path.name for path in pages}
    missing = required_pages - present_pages
    if missing:
        raise SystemExit("missing expected marketing pages: " + ", ".join(sorted(missing)))

    # The CC BY 4.0 attribution is mandatory for this template.
    for path in pages:
        content = path.read_text(encoding="utf-8")
        if "htmlcodex.com" not in content.lower():
            raise SystemExit(f"{path.name}: HTML Codex attribution/backlink was removed")

    print(f"Prepared {len(pages)} PermX marketing pages; local links and attribution verified.")


if __name__ == "__main__":
    main()
