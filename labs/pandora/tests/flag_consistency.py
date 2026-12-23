#!/usr/bin/env python3
from __future__ import annotations
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION = '0.1.0'
FLAG_RE = re.compile(r'^TTP\{[a-z0-9_]+\}$')

def main() -> None:
    manifest_path = ROOT / 'flags/releases' / (VERSION + '.json')
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    assert manifest.get('schema_version') == 1
    assert manifest.get('version') == VERSION
    assert set(manifest.get('flags', {})) == {'web', 'user', 'root'}
    for name in ('web', 'user', 'root'):
        value = (ROOT / 'flags' / (name + '.txt')).read_text(encoding='utf-8').strip()
        assert FLAG_RE.fullmatch(value), name + ' Flag has invalid format'
        assert manifest['flags'][name] == value, name + ' Flag differs from release manifest'
    assert len(set(manifest['flags'].values())) == 2
    print('PASS: Pandora User/Root Flags match release ' + VERSION)

if __name__ == '__main__':
    main()
