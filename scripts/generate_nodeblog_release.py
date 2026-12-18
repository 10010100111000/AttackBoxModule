#!/usr/bin/env python3
"""Generate stable NodeBlog Flags and matching learner Challenge Markdown."""
from __future__ import annotations
import argparse, base64, json, re, secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs" / "nodeblog"
FLAGS = LAB / "flags"
RELEASES = FLAGS / "releases"
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[a-z0-9]+(?:[.-][a-z0-9]+)*)?$")
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
FENCE = chr(96) * 3

def new_flag():
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"

def challenge_markdown(category, tags, summary, level, intro, task, stages):
    lines = ["---", f"category: {category}", "tags:"]
    lines.extend(f"  - {tag}" for tag in tags)
    lines.extend([f"summary: {json.dumps(summary, ensure_ascii=False)}", f"level: {level}", "lab: nodeblog", "---", "", intro, "", task, ""])
    for title, prompt, answer, hint in stages:
        lines.extend([FENCE + "quiz", f"title: {title}", "kind: flag", "prompt: |",
                      f"  {prompt}", f'answer: "{answer}"', "match: trim", "hint: |",
                      f"  {hint}", FENCE, ""])
    return "\n".join(lines)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    version = parser.parse_args().version
    if not VERSION_RE.fullmatch(version):
        raise SystemExit("version must be numeric semver, e.g. 1.0.0")
    RELEASES.mkdir(parents=True, exist_ok=True)
    manifest_path = RELEASES / f"{version}.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        flags = manifest.get("flags", {})
        if manifest.get("version") != version or set(flags) != {"flag01", "flag02", "flag03"}:
            raise SystemExit("invalid existing release manifest")
        if len(set(flags.values())) != 3 or not all(FLAG_RE.fullmatch(v) for v in flags.values()):
            raise SystemExit("manifest contains invalid or duplicate Flags")
        action = "reused"
    else:
        values = [new_flag() for _ in range(3)]
        while len(set(values)) != 3:
            values = [new_flag() for _ in range(3)]
        flags = dict(zip(("flag01", "flag02", "flag03"), values))
        manifest = {"version": version, "format": "TTP{16-lowercase-base32}", "flags": flags}
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"

    (FLAGS / "flag01.txt").write_text(flags["flag01"] + "\n", encoding="utf-8")
    (FLAGS / "flag02.txt").write_text(flags["flag02"] + "\n", encoding="utf-8")
    (FLAGS / "user.txt").write_text(flags["flag03"] + "\n", encoding="utf-8")

    docs = {
        ROOT / "challenges/nodeblog-nosql/Backstage Pass.md":
            challenge_markdown(
                "Web Security", ["NoSQLi"],
                "一篇对外开放的社区博客，将部分编辑内容留给作者查看。", "easy",
                "NodeBlog 是一个开放浏览的社区博客。访客可以阅读公开文章，作者登录后则能进入编辑区域。",
                "请从公开首页开始，检查作者访问流程，并取得受限内容中保存的 Flag。" + chr(10) * 2 + "**访问入口：** http://<靶机 IP>:5000/",
                [("Flag 01 — Staff Notes", "提交受限编辑内容中保存的完整 Flag。", flags["flag01"], "先观察登录请求的 Content-Type 和请求体结构。比较普通表单字段与 JSON 中同名字段的类型差异，确认服务端是否把客户端提供的对象直接交给数据库查询。")],
            ),
        ROOT / "challenges/nodeblog-xxe/Paper Trail.md":
            challenge_markdown(
                "Web Security", ["NoSQLi", "XXE"],
                "编辑团队通过文章导入流程整理外部草稿。导入内容会经过哪些处理？", "medium",
                "NodeBlog 的编辑团队会通过文章导入流程整理外部草稿。",
                "请先完成作者访问阶段，再评估导入功能对文章内容的处理方式，并确认是否有超出预期的信息被带入编辑页面。" + chr(10) * 2 + "**访问入口：** http://<靶机 IP>:5000/" + chr(10) * 2 + "本挑战会重新考核作者访问阶段，并在此基础上继续检查文章导入流程。",
                [("Flag 01 — Staff Notes Review", "重新完成作者访问阶段，提交受限内容中保存的完整 Flag。", flags["flag01"], "从公开登录页重新开始。检查登录接口如何处理 JSON 数据类型，并确认密码字段是否始终被当作字符串。"),
                 ("Flag 02 — Import Result", "完成文章导入流程的评估，提交其中保存的第二枚完整 Flag。", flags["flag02"], "使用正常文章 XML 观察导入结果，再检查 XML 文档类型声明和外部实体的处理方式。关注实体内容是否可能来自 XML 文档以外的资源。")],
            ),
        ROOT / "challenges/nodeblog-complete/Ghost Session.md":
            challenge_markdown(
                "Web Security", ["NoSQLi", "XXE", "Insecure Deserialization"],
                "NodeBlog 为作者提供文章编辑与草稿导入功能，请检查内容管理流程和应用身份验证之间的安全边界。", "hard",
                "NodeBlog 是一个社区博客平台，访客可以浏览公开文章，作者可以维护内容，编辑团队也会导入外部草稿。请从公开页面开始，评估平台内容管理与身份验证的安全边界。",
                "**访问入口：** http://<靶机 IP>:5000/" + chr(10) * 2 + "完成对博客平台的整体安全评估，并提交本题要求的各项 Flag。",
                [("Flag 01 — Authentication Review", "完成作者访问阶段，提交受限内容中保存的完整 Flag。", flags["flag01"], "先从公开登录页开始，检查 JSON 登录请求中密码字段的数据类型，以及后端构造数据库查询的方式。"),
                 ("Flag 02 — Import Result Review", "完成文章导入流程的评估，提交第二枚完整 Flag。", flags["flag02"], "检查文章 XML 导入功能使用的解析器配置。留意 DTD、外部实体和实体替换选项。"),
                 ("Flag 03 — Application Access", "完成应用会话处理阶段，提交 Web 应用运行账户持有的完整 Flag。", flags["flag03"], "结合前一阶段取得的应用源码，追踪 auth Cookie 的解析、反序列化和签名校验顺序。重点检查危险操作是否发生在验证之前。")],
            ),
    }
    for path, content in docs.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    print(f"NodeBlog release {version}: {action}; 3 unique 80-bit Flags")
    print(f"Manifest: {manifest_path.relative_to(ROOT)}")
    print(f"Generated {len(docs)} Challenge documents; Flag values are not printed.")

if __name__ == "__main__":
    main()
