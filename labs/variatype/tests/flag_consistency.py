import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
release = json.loads((root / "flags/releases/0.1.0.json").read_text())
expected = release["flags"]
assert (root / "flags/user.txt").read_text().strip() == expected["user"]
assert (root / "flags/root.txt").read_text().strip() == expected["root"]
challenges = [
    Path(__file__).resolve().parents[3] / "challenges/variatype/VariaType.md",
]
for path in challenges:
    text = path.read_text()
    for value in expected.values():
        if value in text:
            assert text.count(value) == 1
print("VariaType release manifest and challenge answers: PASS")
