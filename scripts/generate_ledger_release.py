#!/usr/bin/env python3
import argparse,base64,json,re,secrets
from pathlib import Path
R=Path(__file__).resolve().parents[1]; L=R/'labs/ledger'; N=('invoice','inventory','office')
def main():
 p=argparse.ArgumentParser();p.add_argument('--version',required=True);p.add_argument('--check',action='store_true');a=p.parse_args()
 if not re.fullmatch(r'(0|[1-9]\\d*)\\.(0|[1-9]\\d*)\\.(0|[1-9]\\d*)',a.version): raise SystemExit('Use semantic version')
 m=L/'flags/releases'/f'{a.version}.json'
 if m.exists(): d=json.loads(m.read_text())
 elif a.check: raise SystemExit('Manifest missing')
 else:
  d={'version':a.version,'format':'TTP{16-lowercase-base32}','flags':{n:'TTP{'+base64.b32encode(secrets.token_bytes(10)).decode().rstrip('=').lower()+'}' for n in N}};m.parent.mkdir(parents=True,exist_ok=True);m.write_text(json.dumps(d,indent=2)+'\\n')
 f=d['flags']; assert d['version']==a.version and set(f)==set(N) and len(set(f.values()))==3
 paths=[R/'challenges/idor/ledger-invoice/Invoice-Archive.md',R/'challenges/business-logic/ledger-stock/Stock-Transfer.md',R/'challenges/idor/ledger-admin/Office-Directory.md']
 expected=[[f['invoice']],[f['invoice'],f['inventory']],[f['invoice'],f['inventory'],f['office']]]
 for path,answers in zip(paths,expected):
  s=path.read_text(); found=re.findall(r'(?m)^answer: \"([^\"]+)\"$',s); assert len(found)==len(answers)
  if a.check: assert found==answers
  else:
   it=iter(answers);s=re.sub(r'(?m)^answer: \"[^\"]+\"$',lambda _: 'answer: \"'+next(it)+'\"',s);path.write_text(s)
 if not a.check:
  for n,v in f.items():(L/'flags'/f'{n}.txt').write_text(v+'\\n')
 print('Ledger release synchronized')
if __name__=='__main__':main()
