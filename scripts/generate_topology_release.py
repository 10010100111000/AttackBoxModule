#!/usr/bin/env python3
"""Validate the immutable Topology release and player-facing Quiz answers."""
import argparse, json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/topology"
NAMES = ("web","user","root")
FLAG_RE = re.compile(r"TTP\{[a-z2-7]{16}\}")
CHALLENGES = {
 "topology-web": (ROOT / "challenges/topology-web/LaTeX File Disclosure.md", ["web"]),
 "topology-user": (ROOT / "challenges/topology-user/SSH Credential Reuse.md", ["user"]),
 "topology-linux": (ROOT / "challenges/topology-linux/Topology.md", ["web","user","root"]),
}
def main():
 parser=argparse.ArgumentParser(); parser.add_argument("--version",required=True); parser.add_argument("--check",action="store_true"); args=parser.parse_args()
 path=LAB/"flags/releases"/(args.version+".json")
 if not path.is_file(): raise SystemExit("Missing immutable release manifest: "+str(path))
 manifest=json.loads(path.read_text(encoding="utf-8")); values=manifest.get("flags",{})
 if manifest.get("lab")!="topology" or manifest.get("version")!=args.version: raise SystemExit("Topology manifest lab/version mismatch")
 if set(values)!=set(NAMES) or any(not isinstance(values.get(n),str) or not FLAG_RE.fullmatch(values[n]) for n in NAMES): raise SystemExit("Topology Flag format mismatch")
 if len(set(values.values()))!=len(NAMES): raise SystemExit("Topology Flags must be distinct")
 for name in NAMES:
  if (LAB/"flags"/(name+".txt")).read_text(encoding="utf-8") != values[name]+"\n": raise SystemExit("Image Flag seed mismatch: "+name)
 for slug,(challenge,names) in CHALLENGES.items():
  content=challenge.read_text(encoding="utf-8")
  if not re.search(r"(?m)^lab: topology$",content): raise SystemExit("Missing Topology Lab binding: "+slug)
  answers=re.findall(r'(?m)^answer: "([^"]+)"$',content)
  if answers != [values[n] for n in names]: raise SystemExit("Challenge Quiz answers mismatch: "+slug)
 print("Topology "+args.version+": manifest, image seeds and Quiz answers match")
if __name__=="__main__": main()
