#!/usr/bin/env python3
from __future__ import annotations
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--version', required=True)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    flags = {
        'web': (ROOT / 'flags/web.txt').read_text(encoding='utf-8').strip(),
        'user': (ROOT / 'flags/user.txt').read_text(encoding='utf-8').strip(),
        'root': (ROOT / 'flags/root.txt').read_text(encoding='utf-8').strip(),
    }
    if any(not value.startswith('TTP{') or not value.endswith('}') for value in flags.values()):
        raise SystemExit('invalid Flag format')
    payload = {'schema_version': 1, 'version': args.version, 'flags': flags}
    target = ROOT / 'flags/releases' / (args.version + '.json')
    rendered = json.dumps(payload, ensure_ascii=False, indent=2) + '\n'
    if args.check:
        if not target.is_file() or target.read_text(encoding='utf-8') != rendered:
            raise SystemExit('release manifest is missing or out of sync: ' + str(target))
        print('PASS: Pandora Flag manifest ' + args.version)
    else:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(rendered, encoding='utf-8')
        print('generated: ' + str(target))

if __name__ == '__main__':
    main()
