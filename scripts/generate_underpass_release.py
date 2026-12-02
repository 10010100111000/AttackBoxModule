#!/usr/bin/env python3
"""Reuse immutable release Flags and synchronize Underpass Challenge answers."""
import argparse
import base64
import json
from pathlib import Path
import re
import secrets

ROOT=Path(__file__).resolve().parents[1]
DIR=ROOT/"labs/underpass/flags"
MAPPING={
 ROOT/"challenges/integrated/underpass/Underpass.md":("user","root"),
 ROOT/"challenges/network-services/underpass/snmp.md":("user",),
 ROOT/"challenges/linux-privilege-escalation/underpass/mosh.md":("root",),
}

def new_flag():
 return "TTP{"+base64.b32encode(secrets.token_bytes(10)).decode().rstrip("=").lower()+"}"

def main():
 p=argparse.ArgumentParser()
 p.add_argument("--version",required=True)
 v=p.parse_args().version
 if not re.fullmatch(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)",v): raise SystemExit("version must be x.y.z")
 release=DIR/"releases"/(v+".json")
 release.parent.mkdir(parents=True,exist_ok=True)
 if release.exists():
  data=json.loads(release.read_text())
  if data.get("version")!=v: raise SystemExit("manifest mismatch")
  flags=data["flags"]
 else:
  flags={"user":new_flag(),"root":new_flag()}
  release.write_text(json.dumps({"version":v,"flags":flags},indent=2)+"\n")
 if set(flags)!={"user","root"} or flags["user"]==flags["root"]: raise SystemExit("invalid stage flags")
 for k,f in flags.items():
  if not re.fullmatch(r"TTP\{[a-z2-7]{16}\}",f): raise SystemExit("invalid flag")
  (DIR/(k+".txt")).write_text(f+"\n")
 for path,stages in MAPPING.items():
  text=path.read_text()
  if not re.search(r"(?m)^lab: underpass$",text): raise SystemExit(f"lab mismatch: {path}")
  matches=re.findall(r'(?m)^answer: "[^"]+"$',text)
  if len(matches)!=len(stages): raise SystemExit(f"stage mismatch: {path}")
  it=iter(stages)
  path.write_text(re.sub(r'(?m)^answer: "[^"]+"$',lambda _:f'answer: "{flags[next(it)]}"',text))
 print(f"underpass {v}: synchronized image flags and {len(MAPPING)} Challenges")

if __name__=="__main__":main()
