#!/usr/bin/env python3
"""Validate Titanic's immutable Flag manifest and Challenge bindings."""
import json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
LAB=ROOT/"labs/titanic"
VERSION="0.1.0"
NAMES=("user","root")
CHALLENGES={"titanic-web":("challenges/titanic-web/Titanic Booking.md",("user",)),"titanic-linux":("challenges/titanic-linux/Titanic Root.md",("user","root"))}
MAPPING={"titanic-web":["user-flag"],"titanic-linux":["user-flag","root-flag"]}
FLAG_RE=re.compile(r"^TTP\{[a-z2-7]{16}\}$")
def fail(message): raise SystemExit("Titanic release validation failed: "+message)
def main():
    path=LAB/"flags/releases"/(VERSION+".json")
    if not path.is_file(): fail("missing versioned release manifest")
    manifest=json.loads(path.read_text()); flags=manifest.get("flags",{})
    if manifest.get("lab")!="titanic" or manifest.get("version")!=VERSION: fail("manifest Lab/version mismatch")
    if set(flags)!=set(NAMES) or any(not isinstance(flags[n],str) or not FLAG_RE.fullmatch(flags[n]) for n in NAMES): fail("manifest Flag set or format invalid")
    if len(set(flags.values()))!=2: fail("release Flags must be distinct")
    for name in NAMES:
        flag_file=LAB/"flags"/(name+".txt")
        if not flag_file.is_file() or flag_file.read_text().strip()!=flags[name]: fail("baked "+name+" Flag differs from manifest")
    for slug,(relative,names) in CHALLENGES.items():
        challenge=ROOT/relative
        if not challenge.is_file(): fail("missing Challenge "+slug)
        content=challenge.read_text()
        if not re.search(r"(?m)^lab: titanic$",content): fail(slug+" is not bound to Titanic")
        if re.search(r"(?m)^hint:",content): fail(slug+" must not define a hint")
        answers=re.findall(r'(?m)^answer: "([^"]+)"$',content)
        if answers!=[flags[name] for name in names]: fail(slug+" answer list differs from manifest")
    mapping=json.loads((LAB/"writeup-challenges.json").read_text())
    if mapping.get("schema_version")!=1 or mapping.get("challenges")!=MAPPING: fail("writeup mapping differs from Challenge stages")
    print("PASS: Titanic 0.1.0 manifest, baked Flags and Challenge answers are consistent.")
    print("Flag values are intentionally not printed.")
if __name__=="__main__": main()
