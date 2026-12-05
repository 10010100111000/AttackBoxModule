#!/usr/bin/env python3
"""Generate or verify immutable Business Logic Arena Flag releases."""
from __future__ import annotations
import argparse, base64, json, re, secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LAB = ROOT / "labs/business-logic-arena"
SEEDS = {
    "article": "article.txt",
    "billing": "billing.txt",
    "gift_card": "gift-card.txt",
    "restaurant_fractional": "restaurant-fractional.txt",
    "restaurant_modifiers": "restaurant-modifiers.txt",
    "restaurant_loyalty": "restaurant-loyalty.txt",
}
CHALLENGES = {
    "marketplace-article-pricing": ("article", "challenges/marketplace-article-pricing/Article Pricing.md"),
    "marketplace-fee-offer": ("billing", "challenges/marketplace-fee-offer/Fee Offer.md"),
    "marketplace-gift-card": ("gift_card", "challenges/marketplace-gift-card/Gift Card Redemption.md"),
    "restaurant-fractional-quantity": ("restaurant_fractional", "challenges/restaurant-fractional-quantity/Restaurant Quantity.md"),
    "restaurant-modifier-limit": ("restaurant_modifiers", "challenges/restaurant-modifier-limit/Restaurant Modifiers.md"),
    "restaurant-cod-rewards": ("restaurant_loyalty", "challenges/restaurant-cod-rewards/Restaurant Loyalty.md"),
}
PATTERN = re.compile(r"TTP\{[a-z2-7]{16}\}")
VERSION = re.compile(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)")


def new_flag():
    value = base64.b32encode(secrets.token_bytes(10)).decode().rstrip("=").lower()
    return f"TTP{{{value}}}"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not VERSION.fullmatch(args.version):
        raise SystemExit("Use a semantic version such as 0.1.0")
    manifest_path = LAB / "flags" / "releases" / f"{args.version}.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    elif args.check:
        raise SystemExit(f"Missing immutable release manifest: {manifest_path}")
    else:
        manifest = {"version": args.version, "format": "TTP{16-lowercase-base32}",
                    "flags": {name: new_flag() for name in SEEDS}}
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    flags = manifest.get("flags", {})
    if manifest.get("version") != args.version or set(flags) != set(SEEDS):
        raise SystemExit("Invalid Business Logic Arena Flag manifest")
    if len(set(flags.values())) != len(SEEDS) or any(not isinstance(v, str) or not PATTERN.fullmatch(v) for v in flags.values()):
        raise SystemExit("All Arena Flags must be distinct TTP base32 values")
    for key, filename in SEEDS.items():
        path = LAB / "flags" / filename
        expected = flags[key] + "\n"
        if args.check:
            if not path.is_file() or path.read_text(encoding="utf-8") != expected:
                raise SystemExit(f"Flag seed does not match manifest: {path}")
        else:
            path.write_text(expected, encoding="utf-8")
    for slug, (key, relative) in CHALLENGES.items():
        path = ROOT / relative
        body = path.read_text(encoding="utf-8")
        found = re.findall(r'(?m)^answer: "([^"]+)"$', body)
        if args.check:
            if found != [flags[key]]:
                raise SystemExit(f"Challenge answer does not match manifest: {path}")
        else:
            if len(found) != 1:
                raise SystemExit(f"{path}: expected exactly one Quiz answer")
            body = re.sub(r'(?m)^answer: "[^"]+"$', f'answer: "{flags[key]}"', body)
            path.write_text(body, encoding="utf-8")
    print(f"Business Logic Arena release {args.version}: {'verified' if args.check else 'generated/reused'}; {len(SEEDS)} Flags and {len(CHALLENGES)} Challenges")


if __name__ == "__main__":
    main()
