#!/usr/bin/env python3
"""Generate versioned four-Flag Gavel releases and synchronize seeds and Challenges."""
from __future__ import annotations
import argparse, base64, json, re, secrets
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
LAB=ROOT/"labs/gavel"
FLAGS=LAB/"flags"
MANIFESTS=FLAGS/"releases"
CHALLENGES=[
 ROOT/"challenges/gavel-pdo/Gavel-Sort-Order.md",
 ROOT/"challenges/gavel-runkit/Gavel-Rules.md",
 ROOT/"challenges/gavel-user/Gavel-User.md",
 ROOT/"challenges/gavel-complete/Gavel-Complete.md",
]
VERSION_RE=re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[a-z0-9]+(?:[.-][a-z0-9]+)*)?$")
FLAG_RE=re.compile(r"^TTP\{[a-z2-7]{16}\}$")
ANSWER_RE=re.compile(r'(?m)^answer: "([^"]+)"$')
def new_flag():
 return "TTP{"+base64.b32encode(secrets.token_bytes(10)).decode().rstrip("=").lower()+"}"
def validate(flags):
 if set(flags)!={"flag01","web","user","root"} or len(set(flags.values()))!=4: raise SystemExit("Gavel requires four distinct Flags")
 if any(not isinstance(v,str) or not FLAG_RE.fullmatch(v) for v in flags.values()): raise SystemExit("Invalid Gavel Flag format")
def main():
 p=argparse.ArgumentParser();p.add_argument("--version",required=True);version=p.parse_args().version
 if not VERSION_RE.fullmatch(version): raise SystemExit("version must be semver, e.g. 0.1.0")
 MANIFESTS.mkdir(parents=True,exist_ok=True);mp=MANIFESTS/f"{version}.json"
 if mp.exists():
  m=json.loads(mp.read_text()); 
  if m.get("version")!=version: raise SystemExit("manifest version mismatch")
  flags=m.get("flags");validate(flags);action="reused"
 else:
  flags={k:new_flag() for k in ("flag01","web","user","root")}
  while len(set(flags.values()))!=4: flags={k:new_flag() for k in ("flag01","web","user","root")}
  validate(flags);m={"version":version,"format":"TTP{16-lowercase-base32}","flags":flags}
  mp.write_text(json.dumps(m,indent=2)+"\n");action="generated"
 for k,v in flags.items(): (FLAGS/f"{k}.txt").write_text(v+"\n")
 answers=[[flags["flag01"]],[flags["flag01"],flags["web"]],[flags["flag01"],flags["web"],flags["user"]],[flags["flag01"],flags["web"],flags["user"],flags["root"]]]
 for path,expected in zip(CHALLENGES,answers):
  text=path.read_text()
  if not re.search(r"(?m)^lab: gavel$",text): raise SystemExit(f"Challenge not mapped to gavel: {path}")
  matches=[]
  offset=0; inside=False; fence=None; body_start=0; body_lines=[]
  for line in text.splitlines(keepends=True):
   stripped=line.strip()
   if not inside and stripped in (chr(96)*3+"quiz","~~~quiz"):
    inside=True; fence=stripped[:3]; body_start=offset+len(line); body_lines=[]
   elif inside and stripped==fence:
    body="".join(body_lines)
    if re.search(r"(?m)^kind: flag$",body):
     answer=ANSWER_RE.search(body)
     if not answer: raise SystemExit(f"{path}: Flag Quiz has no answer")
     matches.append((body_start+answer.start(),body_start+answer.end()))
    inside=False; fence=None
   elif inside:
    body_lines.append(line)
   offset+=len(line)
  if inside: raise SystemExit(f"{path}: unclosed Quiz block")
  if len(matches)!=len(expected): raise SystemExit(f"{path}: expected {len(expected)} Flag answers, found {len(matches)}")
  for (start,end),value in reversed(list(zip(matches,expected))): text=text[:start]+f'answer: "{value}"'+text[end:]
  path.write_text(text)
 print(f"Gavel {version}: {action}; four Flag seeds and cumulative Challenge answers synchronized")
if __name__=="__main__": main()
