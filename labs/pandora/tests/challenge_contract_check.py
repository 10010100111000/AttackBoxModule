#!/usr/bin/env python3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1].parents[1]
WEB = ROOT / 'challenges/pandora-web/Pandora FMS 内部控制台.md'
FULL = ROOT / 'challenges/pandora/Pandora 从监控服务到 Root.md'
FLAGS = {
    'web': 'TTP{pandora_console_event_6d3a91b8e4c2750f}',
    'user': 'TTP{pandora_matt_742_3f9d0a6c7b2e1d85}',
    'root': 'TTP{pandora_root_742_8a6c1d3e9f2b7054}',
}

def frontmatter(text: str) -> str:
    if not text.startswith('---\n'):
        raise AssertionError('Challenge is missing YAML front matter')
    end = text.find('\n---\n', 4)
    if end < 0:
        raise AssertionError('Challenge YAML front matter is not closed')
    return text[4:end]

def main() -> None:
    web = WEB.read_text(encoding='utf-8')
    full = FULL.read_text(encoding='utf-8')
    web_meta = frontmatter(web)
    full_meta = frontmatter(full)
    assert 'lab: pandora' in web_meta and 'category: Web Security' in web_meta
    assert 'lab: pandora' in full_meta and 'category: Linux Privilege Escalation' in full_meta
    assert 'flag: ' + FLAGS['web'] in web_meta
    assert 'flag: ' + FLAGS['root'] in full_meta
    assert all(value in full_meta for value in FLAGS.values())
    assert FLAGS['web'] not in web.replace(web_meta, '') or FLAGS['web'] in web_meta
    assert FLAGS['user'] not in web_meta and FLAGS['root'] not in web_meta
    for text in (web, full):
        assert '\n## Quiz\n' in text
        assert '\n## Hint\n' in text
        assert 'README.md' not in text
    assert 'tevento.evento' in web and 'Events' in web
    print('PASS: Pandora Web and cumulative Challenge scopes/answers are consistent')

if __name__ == '__main__':
    main()
