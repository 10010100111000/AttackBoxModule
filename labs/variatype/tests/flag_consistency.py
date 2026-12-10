import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
repo = Path(__file__).resolve().parents[3]
release = json.loads((root / "flags/releases/0.1.0.json").read_text())
expected = release["flags"]

assert (root / "flags/user.txt").read_text().strip() == expected["user"]
assert (root / "flags/root.txt").read_text().strip() == expected["root"]

full_challenge = repo / "challenges/variatype/VariaType.md"
full_text = full_challenge.read_text()
assert "category: Linux Privilege Escalation" in full_text
assert full_text.count("title: 获取字体处理操作员的 Flag") == 1
assert full_text.count("title: 获取系统管理员的 Flag") == 1
for value in expected.values():
    assert full_text.count(value) == 1

web_challenge = repo / "challenges/variatype-web/字体交付.md"
web_text = web_challenge.read_text()
assert "category: Web Security" in web_text
assert "kind: question" in web_text
assert 'answer: "www-data"' in web_text
assert "kind: flag" not in web_text
assert "TTP{" not in web_text

print("VariaType release Manifest, cumulative Flag answers and Web knowledge question: PASS")
