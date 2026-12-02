#!/usr/bin/env python3
"""Versioned immutable Flag pairs, baked image seeds and reusable Down Challenges."""
import argparse
import base64
import json
import pathlib
import re
import secrets

ROOT=pathlib.Path(__file__).resolve().parents[1]
FLAGS=ROOT/"labs/down/flags"
RELEASES=FLAGS/"releases"
VERSION=re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")
FLAG=re.compile(r"^TTP\{[a-z2-7]{16}\}$")
CHALLENGES={
    ROOT/"challenges/integrated/down/Down.md":("user","root"),
    ROOT/"challenges/file-security/down/source-review.md":("user",),
    ROOT/"challenges/linux-privilege-escalation/down/vault-recovery.md":("root",),
}

def random_flag():
    return "TTP{"+base64.b32encode(secrets.token_bytes(10)).decode().rstrip("=").lower()+"}"

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--version",required=True)
    version=parser.parse_args().version
    if not VERSION.fullmatch(version):
        raise SystemExit("Release version must be numeric x.y.z")
    if version=="0.1.0":
        raise SystemExit("0.1.0 is historical Web-only; use >=0.2.0")
    RELEASES.mkdir(parents=True,exist_ok=True)
    path=RELEASES/(version+".json")
    if path.exists():
        manifest=json.loads(path.read_text())
        flags=manifest.get("flags")
        if manifest.get("version")!=version or not isinstance(flags,dict):
            raise SystemExit("Existing release format mismatch")
    else:
        flags={"user":random_flag(),"root":random_flag()}
        while flags["user"]==flags["root"]:
            flags["root"]=random_flag()
        manifest={"version":version,"flags":flags}
        path.write_text(json.dumps(manifest,indent=2)+"\n")
    if set(flags)!={"user","root"} or len(set(flags.values()))!=2 or not all(isinstance(v,str) and FLAG.fullmatch(v) for v in flags.values()):
        raise SystemExit("Invalid or duplicate Down Flags")
    for name,value in flags.items():
        (FLAGS/(name+".txt")).write_text(value+"\n")
    for path,names in CHALLENGES.items():
        content=path.read_text()
        if not re.search(r"(?m)^lab: down$",content):
            raise SystemExit(f"Missing down binding in {path}")
        answer=re.compile(r'(?m)^answer: "[^"]+"$')
        found=answer.findall(content)
        if len(found)!=len(names):
            raise SystemExit(f"Wrong Flag count in {path}: {len(found)} instead of {len(names)}")
        iterator=iter(names)
        rewritten=answer.sub(lambda _: 'answer: "'+flags[next(iterator)]+'"',content)
        path.write_text(rewritten)
    print(f"Down {version}: {len(flags)} immutable image seeds; {len(CHALLENGES)} Challenge answers synchronized")

if __name__=="__main__":
    main()
