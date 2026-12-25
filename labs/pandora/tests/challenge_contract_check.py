#!/usr/bin/env python3
from __future__ import annotations
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
WEB = ROOT / 'challenges/pandora-web/Pandora FMS 内部控制台.md'
FULL = ROOT / 'challenges/pandora/Pandora 从监控服务到 Root.md'
SEED = ROOT / 'labs/pandora/database/seed.sql'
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

def quiz_answers(text: str) -> list[str]:
    blocks = re.findall(r'(?ms)^~~~quiz\n(.*?)\n~~~\s*$', text)
    if not blocks:
        raise AssertionError('Challenge has no top-level Quiz blocks')
    answers = []
    for block in blocks:
        if not re.search(r'(?m)^kind: flag$', block):
            raise AssertionError('Pandora Challenge currently supports only objective Flag Quiz blocks')
        match = re.search(r'(?m)^answer: "([^"]+)"$', block)
        if not match:
            raise AssertionError('Flag Quiz has no quoted answer')
        answers.append(match.group(1))
    return answers

def check_frontmatter(meta: str, category: str, expected_tags: set[str]) -> None:
    for field in ('summary:', 'level: medium', 'lab: pandora', 'category: ' + category, 'tags:'):
        assert field in meta, 'missing frontmatter field: ' + field
    assert 'title:' not in meta and 'difficulty:' not in meta and 'flag:' not in meta and 'flags:' not in meta
    tags = set(re.findall(r'(?m)^  - (.+)$', meta))
    assert tags == expected_tags, (tags, expected_tags)

def main() -> None:
    web = WEB.read_text(encoding='utf-8')
    full = FULL.read_text(encoding='utf-8')
    seed = SEED.read_text(encoding='utf-8')
    assert "'initial_wizard', '1'" in seed, 'Pandora initial configuration wizard must be marked complete'
    assert "'welcome_state', '-1'" in seed, 'Pandora WelcomeWindow wizard must be marked finished'
    assert "'autoupdate', '0'" in seed, 'offline Pandora lab must not auto-register or check Update Manager'
    assert "'pandora_uid', 'OFFLINE'" in seed, 'offline Pandora lab must use the upstream explicit unregistered state'
    assert "UPDATE tusuario SET middlename=-1 WHERE id_user='admin';" in seed, 'offline admin must retain the upstream newsletter opt-out state'
    web_meta = frontmatter(web)
    full_meta = frontmatter(full)
    check_frontmatter(web_meta, 'Web Security', {'SQLi'})
    check_frontmatter(full_meta, 'Linux Privilege Escalation', {'SQLi', 'Command Injection', 'File Upload', 'SNMP', 'SSH', 'SUID', 'PATH Hijacking'})
    module_rows = re.findall(
        r"(?m)^\(@agent_(\w+),\s*(\d+),\s*'[^']*',\s*'[^']*',\s*'([^']+)',\s*'[^']*',\s*\d+,\s*\d+,\s*\d+,\s*(\d+),",
        seed,
    )
    module_server_types = {name: int(server_type) for _, _, name, server_type in module_rows}
    expected_server_types = {
        'CPU Usage': 1,
        'Available Memory': 1,
        'Apache Service': 1,
        'ICMP Latency': 2,
        'WAN Interface': 1,
        'MySQL Connections': 1,
        'MySQL Service': 1,
    }
    assert module_server_types == expected_server_types, (
        'Pandora module server-type IDs must reference the upstream tmodule table',
        module_server_types,
    )
    assert quiz_answers(web) == [FLAGS['web']]
    assert quiz_answers(full) == [FLAGS['web'], FLAGS['user'], FLAGS['root']]
    assert FLAGS['user'] not in web and FLAGS['root'] not in web
    assert 'panda.ttp' in web and 'panda.ttp' in full
    assert 'tevento.evento' not in web and 'Events' not in web
    print('PASS: Pandora frontmatter, controlled Tags, Flag Quiz contracts and module server-type seed mappings')

if __name__ == '__main__':
    main()
