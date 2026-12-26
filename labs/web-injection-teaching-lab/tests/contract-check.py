#!/usr/bin/env python3
"""Static release-contract check. This does not substitute for a player E2E."""
import json
import pathlib
import re

repo = pathlib.Path(__file__).resolve().parents[3]
lab = repo / "labs" / "web-injection-teaching-lab"
manifest = json.loads((lab / "flags/releases/1.0.0.json").read_text(encoding="utf-8"))
flags = manifest["flags"]
sources = {
    "catalog_review": lab / "database/schema.sql",
    "document_archive": lab / "seed/audit/archive-review.txt",
    "supplier_import": lab / "seed/audit/receiving-review.txt",
    "email_preview": lab / "public/admin/email-preview.php",
}
challenges = {
    "catalog_review": repo / "challenges/northstar-catalog-review/失控的商品目录.md",
    "document_archive": repo / "challenges/northstar-document-review/越界的文档预览.md",
    "supplier_import": repo / "challenges/northstar-supplier-xml/供应商订单的外部实体.md",
    "email_preview": repo / "challenges/northstar-email-template/邮件模板中的内部备注.md",
}
assert set(flags) == set(sources) == set(challenges)
assert len(set(flags.values())) == len(flags), "Duplicate Flag values"
for key, flag in flags.items():
    assert re.fullmatch(r"TTP\{[a-z0-9]{16}\}", flag), (key, flag)
    assert sources[key].read_text(encoding="utf-8").count(flag) == 1, key
    challenge = challenges[key].read_text(encoding="utf-8")
    assert challenge.count(f'answer: "{flag}"') == 1, key
    assert "lab: web-injection-teaching-lab" in challenge, key
    assert "kind: flag" in challenge, key
    assert challenge.count("~~~quiz") == 2, key
print("Four Flag Manifest / Seed / Challenge contract checks passed.")
