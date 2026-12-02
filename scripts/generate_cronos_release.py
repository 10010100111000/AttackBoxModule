#!/usr/bin/env python3
"""Versioned four-Flag releases and synchronized Cronos Challenge answers."""
from __future__ import annotations
import argparse,base64,json,pathlib,re,secrets

ROOT=pathlib.Path(__file__).resolve().parents[1]
FLAG_DIR=ROOT/"labs/cronos/flags"
RELEASES=FLAG_DIR/"releases"
NAMES=("dns","sql","user","root")
FLAG=re.compile(r"^TTP\{[a-z2-7]{16}\}$")
PATHS={
  ROOT/"challenges/integrated/cronos/Cronos.md":NAMES,
  ROOT/"challenges/network-services/cronos/dns-discovery.md":("dns",),
  ROOT/"challenges/sql-injection/cronos/admin-access.md":("sql",),
  ROOT/"challenges/command-injection/cronos/net-tool.md":("user",),
  ROOT/"challenges/linux-privilege-escalation/cronos/cron-audit.md":("root",),
}
def fresh():
    return "TTP{"+base64.b32encode(secrets.token_bytes(10)).decode().rstrip("=").lower()+"}"
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--version",required=True)
    v=p.parse_args().version
    if not re.fullmatch(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)",v):
        raise SystemExit("Version must be numeric x.y.z")
    RELEASES.mkdir(parents=True,exist_ok=True)
    path=RELEASES/(v+".json")
    if path.exists():
        obj=json.loads(path.read_text())
        if obj.get("version")!=v or not isinstance(obj.get("flags"),dict):
            raise SystemExit("Invalid immutable manifest")
        fs=obj["flags"]
    else:
        fs={k:fresh() for k in NAMES}
        while len(set(fs.values()))!=len(NAMES):
            fs={k:fresh() for k in NAMES}
        path.write_text(json.dumps({"version":v,"flags":fs},indent=2)+"\n")
    if set(fs)!=set(NAMES) or len(set(fs.values()))!=4 or any(not isinstance(v,str) or not FLAG.fullmatch(v) for v in fs.values()):
        raise SystemExit("Expected four unique base32 Flags")
    for key,val in fs.items():
        (FLAG_DIR/(key+".txt")).write_text(val+"\n")
    for file,keys in PATHS.items():
        text=file.read_text()
        if not re.search(r"(?m)^lab: cronos$",text):
            raise SystemExit("Missing Lab binding: "+str(file))
        rx=re.compile(r'(?m)^answer: "[^"]+"$')
        if len(rx.findall(text))!=len(keys):
            raise SystemExit("Wrong quiz count: "+str(file))
        it=iter(keys)
        file.write_text(rx.sub(lambda _:'answer: "'+fs[next(it)]+'"',text))
    print(f"Cronos {v}: four immutable image seeds and five Challenge files synchronized")
if __name__=="__main__":main()
