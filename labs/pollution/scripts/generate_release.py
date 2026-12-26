#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = ROOT.parents[1]
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
CHALLENGE_FLAGS = {
    "web": (REPO_ROOT / "challenges/pollution-web/Pollution Web.md", ("web",)),
    "user": (REPO_ROOT / "challenges/pollution-user/Pollution User.md", ("web", "user")),
    "root": (REPO_ROOT / "challenges/pollution/Pollution.md", ("web", "user", "root")),
}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", default="0.1.0")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    manifest_path = ROOT / "flags" / "releases" / f"{args.version}.json"
    if not manifest_path.is_file():
        raise SystemExit(f"missing fixed release manifest: {manifest_path}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("lab") != "pollution" or manifest.get("version") != args.version:
        raise SystemExit("manifest identity/version mismatch")

    flags = manifest.get("flags", {})
    if set(flags) != {"web", "user", "root"}:
        raise SystemExit("manifest must contain web, user and root flags")

    for stage, value in flags.items():
        if not isinstance(value, str) or not FLAG_RE.fullmatch(value):
            raise SystemExit(f"invalid {stage} flag format")
        flag_path = ROOT / "flags" / f"{stage}.txt"
        current = flag_path.read_text(encoding="utf-8").strip() if flag_path.exists() else ""
        if args.check:
            if current != value:
                raise SystemExit(f"{stage} flag file differs from fixed manifest")
        else:
            flag_path.write_text(value + "\n", encoding="utf-8")
            flag_path.chmod(0o600)

    for stage, (challenge_path, keys) in CHALLENGE_FLAGS.items():
        challenge = challenge_path.read_text(encoding="utf-8")
        answers = []
        for block in challenge.split("~~~quiz")[1:]:
            block = block.split("~~~", 1)[0]
            if "kind: flag" not in block:
                continue
            match = re.search('answer: "([^"]+)"', block)
            if match is None:
                raise SystemExit(f"{stage} Challenge has a Flag Quiz without an answer: {challenge_path}")
            answers.append(match.group(1))
        expected = [flags[key] for key in keys]
        if answers != expected:
            raise SystemExit(f"{stage} Challenge Flag mapping differs from the manifest: {challenge_path}")

    print(f"Pollution Flag manifest {args.version}: {'verified' if args.check else 'synchronized'}")


if __name__ == "__main__":
    main()
