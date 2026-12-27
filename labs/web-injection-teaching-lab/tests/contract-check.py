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
    assert challenge.count("~~~quiz") == 1 and challenge.count("\n~~~\n") == 1, key
questions = {
    "northstar-support-lookup/客服记录的第二次查询.md": "Taylor Reed",
    "northstar-preferences-restore/偏好备份中的意外状态.md": "contrast",
    "northstar-image-processing/图片文件名背后的命令.md": "www-data",
    "northstar-staff-search/员工目录的异常匹配.md": "3",
    "northstar-file-access/仓库价格表为何公开.md": "41.20",
    "northstar-cgi-preview/标签预览中的处理器切换.md": "Apache Server Status",
    "northstar-commission-formula/佣金公式的旧规则.md": "100.00",
    "northstar-order-lookup/订单查询中的身份错配.md": "Morgan Lee",
    "northstar-coupon-legacy/优惠码为何误判有效.md": "Welcome discount",
    "northstar-help-include/帮助页面的重复页脚.md": "2",
    "northstar-product-blind/商品详情的真假分支.md": "404",
    "northstar-support-xss/一条客服消息如何进入后台浏览器.md": "strong",
    "northstar-order-idor/登录后仍能查看别人的订单.md": "89.00",
    "northstar-login-redirect/登录成功后的外部跳转.md": "https://training.example/portal-return",
}
for relative_path, answer in questions.items():
    challenge = (repo / "challenges" / relative_path).read_text(encoding="utf-8")
    assert "category: Web Security" in challenge, relative_path
    assert "lab: web-injection-teaching-lab" in challenge, relative_path
    assert "kind: question" in challenge, relative_path
    assert challenge.count(f'answer: "{answer}"') == 1, relative_path
    assert challenge.count("~~~quiz") == 1 and challenge.count("\n~~~\n") == 1, relative_path
print("Four Flag / Seed and fourteen Question / Challenge contracts passed.")
# The curriculum is the authoritative inventory: reject orphaned questions,
# missing challenge files and accidental duplicate challenge identifiers.
curriculum = json.loads((repo / "catalog/web-curriculum.json").read_text(encoding="utf-8"))
entries = [machine for machine in curriculum["machines"] if machine["id"] == "web-injection-teaching-lab"]
assert len(entries) == 1, "Expected exactly one Northstar curriculum entry"
machine = entries[0]
expected_slugs = {
    path.parent.name for path in challenges.values()
} | {
    relative_path.split("/", 1)[0] for relative_path in questions
}
actual_slugs = machine["challenge_slugs"]
assert len(actual_slugs) == len(set(actual_slugs)), "Duplicate challenge slugs"
assert set(actual_slugs) == expected_slugs, (
    "Catalog and checked challenge inventory disagree",
    sorted(set(actual_slugs) ^ expected_slugs),
)
assert machine["validated_skills"] == [], "Unverified lab cannot claim validated skills"
assert machine["lab_ci_status"] == "unverified", "G3.5/E2E evidence has not been approved"
for slug in actual_slugs:
    files = list((repo / "challenges" / slug).glob("*.md"))
    assert len(files) == 1, (slug, "Expected exactly one challenge file")
print("Catalog and all eighteen Challenge file contracts are consistent.")


