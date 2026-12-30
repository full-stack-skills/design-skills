"""由已获授权的外层编程宿主发起一次原话会话。只在无项目指令时临时提供本轮路由。"""

import argparse
import contextlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from auto_page import discover, profile, shoot
from native_review import claude_turn, codex_turn
from review_cycle import contains, representatives
from review_transfer import load, require, write
from verify_shots import compare, verify


@contextlib.contextmanager
def session_rule(app, host, body):
    path = app / ("CLAUDE.md" if host == "claude" else "AGENTS.md")
    require(not path.exists() and not path.is_symlink(), "已有项目规则，不覆盖")
    with path.open("x", encoding="utf-8") as f:
        f.write(body)
        identity = path.stat()
    try:
        yield
    finally:
        if (
            path.is_file()
            and not path.is_symlink()
            and path.stat().st_ino == identity.st_ino
            and path.read_text(encoding="utf-8") == body
        ):
            path.unlink()


def validate_codex(app, tools, existing):
    require(tools and tools[0]["tool"] == "skill" and tools[0]["exit"] == 0, "缺少主技能首读")
    captured = False
    read = set()
    views = {}
    paired = []
    for item in tools:
        kind = item["tool"]
        if kind == "capture" and item["exit"] == 0:
            captured = True
        elif kind == "brief" and item["exit"] == 0 and captured:
            read.update(item.get("batches", []))
        elif kind == "view_image":
            path = Path(item["path"])
            folder = path.parent.parent.parent
            require(
                folder.parent == app
                and folder not in existing
                and folder.name.startswith(".ui-check-")
                and path.parent == folder / "review/originals"
                and not folder.is_symlink(),
                "本轮以外的图片",
            )
            brief = load(folder / "review/brief.json")
            require(brief["batch"] in read, "未在开图前读取本批完整依据")
            views.setdefault(folder, []).append(path.name)
    require(views, "没有可验证的逐图记录")
    for folder, names in views.items():
        shots = verify(folder / "capture", True)
        compare(folder / "review/originals", shots)
        brief = load(folder / "review/brief.json")
        require(
            shots["screenshots"] == brief["originals"]
            and len(names) == len(set(names))
            and set(names) == set(representatives(brief).values()),
            "错图、漏图或重复开图",
        )
        if (folder / "comparison.json").exists():
            diff = load(folder / "comparison.json")
            require(diff["after"] == brief["batch"], "复验批次不匹配")
            paired.append(diff["before"])
    if any(item["tool"] == "fileChange" for item in tools):
        require(
            any(load(f / "review/brief.json")["batch"] in paired for f in views), "缺少修改前后配对复验"
        )


def validate_claude(tools, joint):
    calls = [t for t in tools if "tool" in t]
    replies = [t for t in tools if "error" in t]
    require(
        calls
        and calls[0].get("skill") == "ui-design-system"
        and calls[0]["tool"] == "Skill"
        and [t["id"] for t in calls] == [t["id"] for t in replies]
        and not any(t["error"] for t in replies),
        "缺少主技能首读、工具被拒或未完成",
    )
    if joint:
        require(
            [t["tool"] for t in calls] == ["Skill", "Read", "Read"]
            and [t.get("file") for t in calls[1:]] == ["brief.json", "receipt.json"]
            and all(t.get("complete") for t in replies[1:]),
            "没有完成本轮受托回读",
        )
    else:
        require(
            any(t.get("capture") and r.get("captured") for t, r in zip(calls, replies)),
            "未确认本轮采集",
        )


def run(app, host, task, review=None):
    body = """## 本轮前端页面
仅处理用户提出的页面实测或修复。第一步加载 ui-design-system，Claude Code 用 Skill，Codex 单独 cat 对应的 SKILL.md。按主技能直接运行 auto_page.py，不要先列目录、读旧报告或另写浏览器程序。根据输出的 brief.json 引用每一项依据和专项，核对新批次每张代表图。目标不在首屏时追加 --focus 和实际选择器。
用户要求修复时，由你直接生成源代码改动，改后用 --recheck 和原采集目录重新验证，逐张看新图。保留前后目录。只读不改源码。没有执行权限立即报告，不重试或引用旧材料。本文件由外层程序管理，不编辑。
"""
    checks = {}
    if review:
        files = [review / "brief.json", review / "receipt.json"]
        body = """## 本轮前端页面实测
本次原话对应的实拍和 Codex 逐图复核已经由授权的外层程序完成。仅回读证据回答用户。第一个工具用 Skill 加载 ui-design-system，其后仅用 Read 依次读取以下两份完整文件各一次。按每项 R、G 引用原文片段和适用范围，按文件名说明 Codex 的观察。你没有亲自看图。不要运行 Bash、编辑或重拍。
""" + "\n".join(str(f.relative_to(app)) for f in files)
    with session_rule(app, host, body):
        lines = (codex_turn if host == "codex" else claude_turn)(app, task)
    answer = ""
    tools = []
    for line in lines:
        msg = json.loads(line)
        if host == "codex":
            item = msg["item"]
            if item["type"] == "agent_message":
                answer = item["text"]
            elif item["type"] == "command_execution":
                command = item["command"]
                action = (
                    "skill"
                    if "ui-design-system/SKILL.md" in command
                    and "前端设计系统与视觉验收" in item["aggregated_output"]
                    else "capture"
                    if "auto_page.py" in command and "采集目录" in item["aggregated_output"]
                    else "brief"
                    if "brief.json" in command and '"originals"' in item["aggregated_output"]
                    else "other"
                )
                event = dict(tool=action, id=item["id"], exit=item["exit_code"])
                if action == "brief":
                    event["batches"] = []
                    for path in app.glob(".ui-check-*/review/brief.json"):
                        if path.parent.parent.name not in command or path.resolve() != path:
                            continue
                        data = load(path)
                        if contains(item["aggregated_output"], data):
                            event["batches"].append(data["batch"])
                tools.append(event)
            else:
                tools.append(item)
        elif msg["type"] == "result" and not msg.get("is_error"):
            answer = msg["result"]
        elif msg["type"] in ("assistant", "user"):
            content = msg["message"]["content"]
            for item in content if isinstance(content, list) else []:
                if item["type"] == "tool_use":
                    arg = item["input"]
                    tool = dict(id=item["id"], tool=item["name"], skill=arg.get("skill"))
                    if item["name"] == "Bash":
                        tool["capture"] = "auto_page.py" in arg.get("command", "")
                    if review and item["name"] == "Read":
                        path = app / arg["file_path"]
                        if path in files:
                            checks[item["id"]] = path
                            tool["file"] = path.name
                    tools.append(tool)
                if item["type"] == "tool_result":
                    result = dict(id=item["tool_use_id"], error=item.get("is_error", False))
                    if any(t.get("capture") and t["id"] == result["id"] for t in tools):
                        result["captured"] = "采集目录 " in str(item.get("content", ""))
                    if result["id"] in checks:
                        text = item["content"]
                        if isinstance(text, list):
                            text = "".join(b.get("text", "") for b in text)
                        result["complete"] = contains(text, load(checks[result["id"]]))
                    tools.append(result)
    require(answer, "宿主未完成")
    return dict(host=host, task=task, tools=tools, answer=answer, temporary_route=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--host", choices=["codex", "claude"], required=True)
    p.add_argument("--temporary-route", required=True, action="store_true")
    p.add_argument("task")
    p.add_argument(
        "--joint-review",
        action="store_true",
        help="已授权的外层只读验收，先实拍并由 Codex 看图，再交给 Claude Code 原话回读",
    )
    p.add_argument("--focus", help="协作验收时将目标放到可见区域")
    args = p.parse_args()
    try:
        require(not args.focus or args.joint_review, "普通会话由宿主自行定位目标")
        app = discover(Path.cwd())
        review = None
        if args.joint_review:
            require(args.host == "claude", "仅用于 Claude Code 回读")
            path = app / "CLAUDE.md"
            require(not path.exists() and not path.is_symlink(), "已有项目规则，不覆盖")
            plan = profile(app, "/")
            plan["focus"] = args.focus
            folder = Path(tempfile.mkdtemp(dir=app, prefix=".ui-check-"))
            shoot(app, plan, folder, task=args.task)
            review = folder / "review"
        existing = set(app.glob(".ui-check-*"))
        result = run(app, args.host, args.task, review)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        if args.host == "codex":
            validate_codex(app, result["tools"], existing)
        if review:
            write(folder / "session.json", result)
        if args.host == "claude":
            validate_claude(result["tools"], bool(review))
    except (OSError, ValueError, subprocess.SubprocessError) as e:
        sys.exit(str(e))
