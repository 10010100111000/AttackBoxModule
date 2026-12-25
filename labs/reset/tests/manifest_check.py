#!/usr/bin/env python3
import json,re
from pathlib import Path
LAB=Path(__file__).resolve().parents[1]; REPO=LAB.parents[1]
m=json.loads((LAB/"flags/releases/1.0.0.json").read_text()); f=m["flags"]
assert m["lab"]=="reset" and m["version"]=="1.0.0"
assert set(f)=={"web","user","root"}
for k,v in f.items():
 assert re.fullmatch(r"TTP\{[a-z0-9_]+\}",v)
 assert (LAB/"flags"/(k+".txt")).read_text().strip()==v
def answers(path):
 s=path.read_text(); out=[]
 for b in re.findall(r"~~~quiz\n(.*?)\n~~~",s,re.S):
  kind=re.search(r"(?m)^kind:\s*(flag|question)$",b)
  ans=re.search(r'^answer:\s*"([^"]+)"$',b,re.M)
  assert kind and ans
  out.append((kind.group(1),ans.group(1)))
 return out
w=answers(REPO/"challenges/reset-web/Admin Login.md")
c=answers(REPO/"challenges/reset/Reset.md")
assert w==[("flag",f["web"])]
assert [x[0] for x in c]==["flag","flag","flag"]
assert {x[1] for x in c}==set(f.values())
assert json.loads((LAB/"writeup-challenges.json").read_text())["challenges"]=={"reset-web":["web-flag"],"reset":["web-flag","user-flag","root-flag"]}
print("PASS: Reset flags, manifest and Challenge answers.")
