"""离线核对一次直接会话和一个采集批次。只输出事件、摘要与判定，不启动宿主、不保存模型输入。"""

import argparse
import base64
import binascii
import hashlib
import json
import re
import sys
from pathlib import Path

from review_cycle import contains, representatives
from review_transfer import load, require
from verify_shots import compare, digest, verify


def pixels(block):
    """按 PNG 原始字节匹配。宿主转换格式、仅返回路径或无图时均无法确认。"""
    if block.get("type") == "input_image":
        url = block.get("image_url", "")
        if not url.startswith("data:image/png;base64,"):
            return None
        data = url.partition(",")[2]
    elif block.get("type") == "image":
        source = block.get("source", {})
        if source.get("type") != "base64" or source.get("media_type") != "image/png":
            return None
        data = source.get("data", "")
    else:
        return None
    try:
        raw = base64.b64decode(data, validate=True)
    except (binascii.Error, ValueError):
        return None
    if raw.startswith(b"\x89PNG\r\n\x1a\n"):
        return hashlib.sha256(raw).hexdigest()


def challenge_passed(calls, text, expected):
    codes = set(re.findall(r"(?<![A-Za-z0-9])[23456789BCEFKMPRTWXYZ]{7}(?![A-Za-z0-9])", text))
    return (
        len(calls) == 1
        and len(codes) == 1
        and "未目视" not in text
        and "Unsupported Image" not in text
        and hashlib.sha256(codes.pop().encode()).hexdigest() == expected
    )


def records(path):
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            if line.strip():
                yield json.loads(line)


def images(host, events, rollout, batch=None, *, all_events=None):
    """只关联已完成的图片工具调用。跨会话不拼接。"""
    if host == "codex":
        require(rollout is not None, "Codex 需本轮原生记录，CLI 摘要没有像素")
        session = next(records(events))
        history = records(rollout)
        meta = next(history)
        require(
            session["type"] == "thread.started"
            and meta["type"] == "session_meta"
            and session["thread_id"] == meta["payload"]["id"],
            "会话不匹配",
        )
        calls = {}
        for row in history:
            if row["type"] != "response_item":
                continue
            item = row["payload"]
            if item["type"] == "custom_tool_call" and item.get("name") == "exec":
                calls[item["call_id"]] = set(
                    re.findall(r"\.ui-check-[A-Za-z0-9_-]+", item.get("input", ""))
                )
            elif item["type"] == "custom_tool_call_output" and item.get("call_id") in calls:
                targets = calls.pop(item["call_id"])
                output = item.get("output")
                for block in output if isinstance(output, list) else []:
                    if sha := pixels(block):
                        if all_events is not None:
                            all_events.append(item["call_id"])
                        # 只有明确指向另一个批次才排除。没有路径时保持保守，跨批同图不自动去重。
                        if batch and len(targets) == 1 and batch not in targets:
                            continue
                        yield sha, item["call_id"], ""
    else:
        calls = {}
        for row in records(events):
            if row["type"] not in ("assistant", "user"):
                continue
            blocks = row["message"]["content"]
            for item in blocks if isinstance(blocks, list) else []:
                if item["type"] == "tool_use" and item["name"] == "Read":
                    calls[item["id"]] = item["input"]["file_path"]
                if (
                    item["type"] == "tool_result"
                    and not item.get("is_error")
                    and item["tool_use_id"] in calls
                ):
                    path = calls.pop(item["tool_use_id"])
                    for block in item["content"] if isinstance(item["content"], list) else []:
                        if sha := pixels(block):
                            yield sha, item["tool_use_id"], path


def selection(rows, host):
    """仅对成功加载的技能计分。区分发现入口、直接和迟到的选用。"""
    aliases = {"responsive-web-layout-check-and-fix": "entry", "ui-design-system": "main"}
    actions = []
    pending = {}
    for row in rows:
        if host == "codex" and row["type"] == "item.completed":
            item = row["item"]
            if item["type"] != "command_execution":
                if item["type"] == "file_change" or item.get("tool") == "view_image":
                    actions.append("other")
                continue
            op = "other"
            for name, heading in [
                ("ui-design-system", "前端设计系统与视觉验收"),
                ("responsive-web-layout-check-and-fix", "网页响应式检查与修复"),
            ]:
                if (
                    name + "/SKILL.md" in item["command"]
                    and heading in item["aggregated_output"]
                    and item["exit_code"] == 0
                ):
                    op = aliases[name]
                    break
            actions.append(op)
        if host == "claude" and row["type"] in ("assistant", "user"):
            parts = row["message"]["content"]
            for part in parts if isinstance(parts, list) else []:
                if part["type"] == "tool_use":
                    if part["name"] == "Skill":
                        pending[part["id"]] = (
                            len(actions),
                            aliases.get(part["input"].get("skill"), "other"),
                        )
                    actions.append("other")
                elif part["type"] == "tool_result" and part.get("tool_use_id") in pending:
                    index, op = pending.pop(part["tool_use_id"])
                    if not part.get("is_error"):
                        actions[index] = op
    if actions[:1] == ["main"]:
        mode = "direct"
    elif actions[:2] == ["entry", "main"]:
        mode = "via-entry"
    elif "main" in actions:
        mode = "late"
    else:
        mode = "missed"
    return dict(
        selection=mode,
        entry_loaded="entry" in actions,
        main_action=actions.index("main") + 1 if "main" in actions else None,
    )


def audit(root, events, rollout=None):
    host = "codex" if rollout else "claude"
    brief = load(root / "review/brief.json")
    shots = verify(root / "capture", True)
    compare(root / "review/originals", shots)
    require(
        brief["originals"] == shots["screenshots"]
        and brief["source_sha256"] == digest(root / "capture/report.json")
        and brief["stack_sha256"] == digest(root / "capture/stack.json"),
        "清单或原图已变化",
    )
    all_events = []
    rows = list(images(host, events, rollout, root.name, all_events=all_events))
    checks = []
    main = command = read = complete = False
    seen_batch = False
    text = ""
    probe_received = False
    first_original = False
    after_probe = []
    requested_probes = 0
    tools = {}
    for row in records(events):
        if host == "codex":
            if row["type"] == "turn.completed":
                complete = True
            if row["type"] != "item.completed":
                continue
            item = row["item"]
            if item["type"] == "tool_call" and item.get("tool") == "view_image":
                checks.append(item["id"])
            if item["type"] != "command_execution":
                continue
            cmd = item["command"]
            out = item["aggregated_output"]
            is_main = (
                "ui-design-system/SKILL.md" in cmd
                and "前端设计系统与视觉验收" in out
                and item["exit_code"] == 0
            )
            main |= is_main
            seen_batch |= "预览任务 " in out and root.name in out
            command |= (
                main
                and "auto_page.py" in cmd
                and "采集目录 " in out
                and root.name in out
                and item["exit_code"] == 0
            )
            read |= command and "brief.json" in cmd and contains(out, brief)
        else:
            if row["type"] == "result":
                complete = not row.get("is_error")
            if row["type"] not in ("assistant", "user"):
                continue
            blocks = row["message"]["content"]
            for part in blocks if isinstance(blocks, list) else []:
                if part["type"] == "tool_use":
                    name = part["name"]
                    if probe_received:
                        after_probe.append(name)
                    if name == "Read" and part["input"].get("file_path", "").endswith(
                        root.name + "/calibration.png"
                    ):
                        requested_probes += 1
                    if name == "Read" and "/review/originals/" in part["input"].get("file_path", ""):
                        first_original = True
                    tools[part["id"]] = (name, part["input"])
                elif part["type"] == "text" and row["type"] == "assistant":
                    if probe_received and not first_original:
                        text += part["text"] + "\n"
                elif part["type"] == "tool_result" and not part.get("is_error"):
                    name, arg = tools.pop(part["tool_use_id"], ("", {}))
                    content = part["content"]
                    if isinstance(content, list):
                        content = "".join(b.get("text", "") for b in content)
                    main |= name == "Skill" and arg.get("skill") == "ui-design-system"
                    seen_batch |= name == "Bash" and "预览任务 " in content and root.name in content
                    probe_received |= (
                        read
                        and name == "Read"
                        and arg["file_path"].endswith(root.name + "/calibration.png")
                    )
                    command |= (
                        main
                        and name == "Bash"
                        and bool(
                            re.fullmatch(
                                r'python3 -I -B "/[^"$`\\\r\n]*/ui-design-system/scripts/claude_capture[.]py"',
                                arg.get("command", ""),
                            )
                        )
                        and root.name in content
                        and "采集目录 " in content
                    )
                    read |= (
                        command
                        and name == "Read"
                        and arg["file_path"].endswith(root.name + "/review/brief.json")
                        and contains(content, brief)
                    )
    require(seen_batch, "本会话无该采集目录，不能复用相同像素")
    result = {}
    for name in dict.fromkeys(representatives(brief).values()):
        sha = brief["originals"][name]["sha256"]
        matched = [
            event
            for h, event, path in rows
            if h == sha and (not path or path.endswith(root.name + "/review/originals/" + name))
        ]
        result[name] = dict(sha256=sha, events=matched)
    once = all(len(r["events"]) == 1 for r in result.values())
    calibration_ok = None
    if host == "claude":
        probe = load(root / "calibration.json")
        require(
            probe["batch"] == brief["batch"] and digest(root / "calibration.png") == probe["image"],
            "校验图变化",
        )
        calls = [
            event
            for h, event, path in rows
            if h == probe["image"] and path.endswith(root.name + "/calibration.png")
        ]
        calibration_ok = (
            requested_probes == 1
            and challenge_passed(calls, text, probe["expected_sha256"])
            and bool(rows)
            and rows[0][0] == probe["image"]
        )
    route = selection(records(events), host)
    return dict(
        **route,
        stopped_after_failed_probe=(
            not after_probe if probe_received and calibration_ok is False else None
        ),
        probe_bytes_matched=(len(calls) == 1 if host == "claude" else None),
        host=host,
        batch=brief["batch"],
        first=route["selection"] == "direct",
        skill=main,
        capture=command,
        full_brief=read,
        completed=complete,
        calibration=calibration_ok,
        images=result,
        original_bytes_once=once and (host == "claude" or len(checks) == len(all_events)),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("batch", type=Path)
    p.add_argument("events", type=Path)
    p.add_argument("--rollout", type=Path, help="仅 Codex，指定同线程的 JSONL")
    args = p.parse_args()
    try:
        data = audit(args.batch, args.events, args.rollout)
        print(json.dumps(data, ensure_ascii=False, indent=2))
        if (
            not all(
                data[k]
                for k in ("first", "skill", "capture", "completed", "full_brief", "original_bytes_once")
            )
            or data["calibration"] is False
        ):
            sys.exit(1)
    except (OSError, ValueError, KeyError, StopIteration) as exc:
        sys.exit("证据不完整 " + str(exc))
