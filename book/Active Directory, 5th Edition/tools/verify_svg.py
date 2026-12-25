#!/usr/bin/env python3
"""Validate SVG diagrams and optionally render PNG previews.

Usage:
    python tools/verify_svg.py image/diagrams
    python tools/verify_svg.py image/diagrams --render-dir /tmp/ad-svg-preview

Requires Python 3.9+. PNG rendering additionally requires cairosvg and Pillow.
Does not make network requests.
"""
import argparse
import io
import re
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

SVG_NS = "http://www.w3.org/2000/svg"
REF_PATTERN = re.compile(r"url\(\s*[\"']?#([^\s\)\"']+)[\"']?\s*\)")
EXTERNAL_PATTERN = re.compile(r"(?i)(?:https?:|//|data:|javascript:)")


def check_svg(path):
    errors = []
    try:
        tree = ET.parse(path)
    except ET.ParseError as exc:
        return [f"XML parse error: {exc}"], None
    root = tree.getroot()
    if root.tag != f"{{{SVG_NS}}}svg":
        errors.append("root element is not in the SVG namespace")
    if not root.get("viewBox"):
        errors.append("missing viewBox")
    ids = set()
    refs = []
    for node in root.iter():
        ident = node.get("id")
        if ident:
            if ident in ids:
                errors.append(f"duplicate id: {ident}")
            ids.add(ident)
        tag = node.tag.rsplit("}", 1)[-1]
        if tag in {"script", "foreignObject"}:
            errors.append(f"disallowed embedded element: {tag}")
        for attr, value in node.attrib.items():
            name = attr.rsplit("}", 1)[-1]
            refs.extend(REF_PATTERN.findall(value))
            if name == "href":
                if value.startswith("#"):
                    refs.append(value[1:])
                elif EXTERNAL_PATTERN.match(value) or value.startswith("/"):
                    errors.append(f"external href on {tag}: {value[:100]}")
        if tag == "style" and node.text:
            refs.extend(REF_PATTERN.findall(node.text))
            if "@import" in node.text:
                errors.append("external style @import")
    for ref in sorted(set(refs) - ids):
        errors.append(f"unresolved internal reference: #{ref}")
    return errors, root


def render_svg(path, target):
    import cairosvg
    from PIL import Image
    target.parent.mkdir(parents=True, exist_ok=True)
    png = cairosvg.svg2png(url=str(path))
    image = Image.open(io.BytesIO(png)).convert("RGBA")
    if image.width == 0 or image.height == 0:
        raise ValueError("zero-sized rendered image")
    if image.getchannel("A").getbbox() is None:
        raise ValueError("render is entirely transparent")
    target.write_bytes(png)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--render-dir", type=Path,
                        help="write PNG previews and verify rendering")
    args = parser.parse_args()
    if not args.directory.is_dir():
        parser.error(f"not a directory: {args.directory}")
    files = sorted(args.directory.rglob("*.svg"))
    if not files:
        parser.error("no SVG files found")
    if args.render_dir:
        try:
            import cairosvg  # noqa: F401
            from PIL import Image  # noqa: F401
        except ImportError as exc:
            parser.error(f"--render-dir requires cairosvg and Pillow: {exc}")
    failed = 0
    for path in files:
        errors, root = check_svg(path)
        if root is not None and args.render_dir and not errors:
            try:
                relative = path.relative_to(args.directory)
                render_svg(path, args.render_dir / relative.with_suffix(".png"))
            except Exception as exc:
                errors.append(f"render error: {exc}")
        if errors:
            failed += 1
            for error in errors:
                print(f"FAIL {path}: {error}")
        else:
            print(f"PASS {path}")
    print(f"Checked {len(files)} SVG files; {failed} failed; "
          f"render={bool(args.render_dir)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
