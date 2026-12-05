#!/usr/bin/env python3
"""Prepare the pinned HTML Codex marketing template without dead placeholder links."""
from __future__ import annotations

from pathlib import Path
from bs4 import BeautifulSoup, NavigableString

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "marketing"
LEGAL_LINKS = {"Privacy Policy", "Terms & Condition", "FAQs & Help", "Cookies", "Help", "FQAs"}


def replace_anchor_with_span(anchor, soup):
    span = soup.new_tag("span")
    for attr in ("class", "title", "aria-label"):
        if anchor.has_attr(attr):
            span[attr] = anchor[attr]
    for child in list(anchor.contents):
        span.append(child.extract())
    anchor.replace_with(span)


def page_target(anchor, label: str) -> str | None:
    if label in {"Join Now", "Explore Courses", "View Course"}:
        return "courses.html"
    if label in {"Read More", "Learn More"}:
        parent = anchor.find_parent(class_="course-item") or anchor.find_parent(class_="courses-item")
        return "courses.html" if parent else "about.html"
    if label in {"About Us", "About"}:
        return "about.html"
    if label in {"Contact Us", "Contact"}:
        return "contact.html"
    if label in {"Home", "Your Site Name", "eLEARNING"}:
        return "index.html"
    if label in {"Courses"}:
        return "courses.html"
    return None


def prepare_page(path: Path) -> None:
    soup = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
    if soup.title:
        soup.title.string = "PermX | E-Learning"

    for brand in soup.select("a.navbar-brand"):
        heading = brand.find(["h1", "h2", "h3"])
        if heading:
            for icon in heading.find_all("i"):
                icon.extract()
            heading.clear()
            heading.append("PermX")

    for anchor in list(soup.find_all("a")):
        label = anchor.get_text(" ", strip=True)
        href = (anchor.get("href") or "").strip()
        classes = anchor.get("class", [])

        if label in LEGAL_LINKS:
            parent = anchor.find_parent("li")
            (parent or anchor).decompose()
            continue

        if href == "https://htmlcodex.com/contact-form":
            anchor.replace_with(NavigableString("Contact form inactive"))
            continue

        if not href:
            target = page_target(anchor, label)
            if target:
                anchor["href"] = target
                if label == "Join Now":
                    anchor.string = "Explore Courses"
                elif label == "Read More":
                    anchor.string = "Learn More"
                elif label == "Your Site Name":
                    anchor.string = "PermX"
                continue
            if not label or "btn-social" in classes or "btn-sm-square" in classes:
                anchor.decompose()
                continue
            replace_anchor_with_span(anchor, soup)
            continue

        if href == "#":
            target = page_target(anchor, label)
            if target:
                anchor["href"] = target
                if label == "Join Now":
                    anchor.string = "Explore Courses"
                elif label == "Read More":
                    anchor.string = "Learn More"
            elif label == "404 Page":
                parent = anchor.find_parent("li")
                (parent or anchor).decompose()

    for node in soup.find_all(string=True):
        if isinstance(node, NavigableString) and "Your Site Name" in str(node):
            node.replace_with(str(node).replace("Your Site Name", "PermX"))

    if path.name == "contact.html":
        for paragraph in soup.find_all("p"):
            if "The contact form is currently inactive." in paragraph.get_text(" ", strip=True):
                paragraph.clear()
                paragraph.append("The contact form is inactive in this training environment. Please use the listed contact details.")
            elif isinstance(node, NavigableString) and "123 Street, New York, USA" in str(node):
                node.replace_with(str(node).replace("123 Street, New York, USA", "PermX Online Campus"))
            elif isinstance(node, NavigableString) and "info@example.com" in str(node):
                node.replace_with(str(node).replace("info@example.com", "admin@permx.htb"))
            elif isinstance(node, NavigableString) and "+012 345 67890" in str(node):
                node.replace_with(str(node).replace("+012 345 67890", "Online support"))
        iframe = soup.find("iframe", src=lambda value: value and "google.com/maps" in value)
        if iframe:
            card = soup.new_tag("div", attrs={"class": "position-relative rounded w-100 h-100 d-flex align-items-center justify-content-center bg-light"})
            message = soup.new_tag("p", attrs={"class": "mb-0 text-center p-4"})
            message.string = "PermX Online Campus"
            card.append(message)
            iframe.replace_with(card)
        form = soup.find("form")
        if form:
            form["onsubmit"] = "return false;"
            button = form.find("button") or form.find("input", attrs={"type": "submit"})
            if button:
                button["type"] = "button"
                button["disabled"] = "disabled"
                if button.name == "input":
                    button["value"] = "Contact form unavailable"
                else:
                    button.clear()
                    button.append("Contact form unavailable")

    path.write_text(str(soup), encoding="utf-8")


def main() -> None:
    if not SITE.is_dir():
        raise SystemExit(f"missing marketing template directory: {SITE}")
    pages = sorted(SITE.glob("*.html"))
    if not pages:
        raise SystemExit("no marketing HTML pages found")
    for path in pages:
        prepare_page(path)

    for path in pages:
        soup = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
        for anchor in soup.find_all("a", href=True):
            href = anchor["href"].strip()
            if not href or href.startswith(("#", "http://", "https://", "mailto:", "tel:", "javascript:")):
                continue
            target = (SITE / href.split("?", 1)[0].split("#", 1)[0]).resolve()
            if not target.exists():
                raise SystemExit(f"{path.name}: broken local link {href}")
    print(f"Prepared {len(pages)} PermX marketing pages; local links verified.")


if __name__ == "__main__":
    main()
