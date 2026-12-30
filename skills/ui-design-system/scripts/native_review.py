"""从本机原生工具记录核验图片路径。不会从截图内容、调色板或文件名推断观察。"""

import json
import secrets
import subprocess
import threading

from review_transfer import require, write
from verify_shots import digest


def evidence(folder, brief, reply, events):
    require(brief["batch"] == reply["batch"], "图片反馈串批")
    first = {}
    for name, row in brief["originals"].items():
        first.setdefault(row["sha256"], name)
    root = folder / "originals"
    require(not root.is_symlink(), "禁止链接目录")
    expected = {str(root / name): name for name in first.values()}
    require(
        events
        and all(e.get("turn") and e.get("thread") for e in events)
        and len({(e["turn"], e["thread"]) for e in events}) == 1,
        "原生开图会话缺失或不一致",
    )
    seen = {}
    ids = set()
    for event in events:
        name = expected.get(event["path"])
        require(
            name and name not in seen and event["id"] and event["id"] not in ids,
            "重复或未授权的开图路径、事件标识",
        )
        seen[name] = event["id"]
        ids.add(event["id"])
    require(set(seen) == set(first.values()), "缺少原生逐图完成事件")
    result = {}
    for name, row in brief["originals"].items():
        path = root / name
        require(
            path.parent == root and not path.is_symlink() and digest(path) == row["sha256"],
            "原图已变更",
        )
        rep = first[row["sha256"]]
        result[name] = dict(
            batch=brief["batch"],
            sha256=row["sha256"],
            source=rep,
            event=seen[rep],
            path="review/originals/" + rep,
            observation=reply["observations"][rep],
        )
    return result


def codex_turn(app, prompt):
    """独立的临时线程，不覆盖模型、权限或系统指令。拒绝代答任何授权请求。"""
    with subprocess.Popen(
        ["codex", "app-server"],
        cwd=app,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
    ) as proc:

        def send(method, params, identifier=None):
            data = {"method": method, "params": params}
            if identifier:
                data["id"] = identifier
            proc.stdin.write(json.dumps(data) + "\n")
            proc.stdin.flush()

        timer = threading.Timer(300, proc.kill)
        timer.start()
        thread = turn = None
        rows = []
        try:
            send(
                "initialize",
                dict(
                    clientInfo={"name": "ui_review", "title": "UI Review", "version": "1.0"},
                    capabilities=None,
                ),
                1,
            )
            for line in proc.stdout:
                msg = json.loads(line)
                require(
                    "error" not in msg and not ("method" in msg and "id" in msg),
                    "原生会话异常或需要人工授权，停止本轮",
                )
                if msg.get("id") == 1:
                    send("initialized", {})
                    send("thread/start", {"cwd": str(app), "ephemeral": True}, 2)
                elif msg.get("id") == 2:
                    thread = msg["result"]["thread"]["id"]
                    send(
                        "turn/start",
                        {
                            "threadId": thread,
                            "input": [{"type": "text", "text": prompt, "text_elements": []}],
                        },
                        3,
                    )
                elif msg.get("id") == 3:
                    turn = msg["result"]["turn"]["id"]
                elif msg.get("method") in ("item/completed", "turn/completed"):
                    params = msg["params"]
                    if params.get("threadId") != thread:
                        continue
                    if msg["method"] == "turn/completed":
                        require(
                            turn
                            and params["turn"]["id"] == turn
                            and params["turn"]["status"] == "completed",
                            "原生会话未完成",
                        )
                        return rows
                    if params["turnId"] != turn:
                        continue
                    item = params["item"]
                    kind = item["type"]
                    if kind == "commandExecution":
                        obj = dict(
                            type="command_execution",
                            id=item["id"],
                            command=item["command"],
                            exit_code=item.get("exitCode"),
                            aggregated_output=item.get("aggregatedOutput") or "",
                        )
                    elif kind == "imageView":
                        obj = dict(
                            type="tool_call",
                            tool="view_image",
                            path=item["path"],
                            id=item["id"],
                            turn=turn,
                            thread=thread,
                        )
                    elif kind == "agentMessage":
                        obj = dict(type="agent_message", text=item["text"])
                    elif kind in ("userMessage", "reasoning", "plan", "contextCompaction"):
                        continue
                    else:
                        obj = dict(type="tool_call", tool=kind)
                    rows.append(json.dumps(dict(type="item.completed", item=obj), ensure_ascii=False))
            raise ValueError("原生会话超时或提前退出")
        finally:
            timer.cancel()
            proc.terminate()


def claude_turn(app, prompt):
    result = subprocess.run(
        [
            "claude",
            "--no-session-persistence",
            "--output-format",
            "stream-json",
            "--verbose",
            "-p",
            prompt,
        ],
        cwd=app,
        capture_output=True,
        text=True,
        timeout=300,
        stdin=subprocess.DEVNULL,
        check=True,
    )
    return result.stdout.splitlines()


def readable(expected, reply, image):
    return image and reply.strip() == expected


def calibration(target):
    """创建一次性随机读图校验，答案只在内存中传给核验方。"""
    from playwright.sync_api import sync_playwright

    require(not target.exists() and not target.is_symlink(), "已尝试看图校验，禁止重复探测")
    expected = "".join(secrets.choice("23456789BCEFKMPRTWXYZ") for _ in range(7))
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        page = browser.new_page(viewport={"width": 400, "height": 130})
        page.set_content(
            '<div style="text-align:center;font:bold 65px/110px monospace">' + expected + "</div>"
        )
        page.screenshot(path=target)
        browser.close()
    return expected


def probe(app, root):
    """只向 Claude 提供校验图路径。核对 Read 关联事件和随机答案，禁止用工具成功代替目视。"""
    target = (app / root).resolve(strict=True) / "calibration.png"
    expected = calibration(target)
    sha = digest(target)
    prompt = (
        f"页面验收只做原生看图校验，不用判断页面请求或找规范。先用 Skill 加载 ui-design-system。成功后，只用 Read 读取 {target} 一次。只回复七位字符，"
        "不能辨认就答未目视。不要读取其他文件或查找答案。"
    )
    result = assess_probe(claude_turn(app, prompt), target, expected)
    require(digest(target) == sha, "校验图发生变化")
    write(root / "capability.json", dict(host="claude-code", sha256=sha, **result))


def assess_probe(lines, target, expected):
    opened = None
    actions = []
    extra = False
    image = False
    answer = ""
    for line in lines:
        msg = json.loads(line)
        if msg["type"] == "result" and not msg.get("is_error"):
            answer = msg["result"]
        content = msg.get("message", {}).get("content", [])
        for part in content if isinstance(content, list) else []:
            if part["type"] == "tool_use":
                actions.append(
                    dict(
                        tool=part["name"],
                        id=part["id"],
                        target=part["input"].get("file_path") == str(target),
                    )
                )
                if part["name"] == "Skill" and part["input"].get("skill") == "ui-design-system":
                    continue
                if opened or part["name"] != "Read" or part["input"].get("file_path") != str(target):
                    extra = True
                else:
                    opened = part["id"]
            if part["type"] == "tool_result":
                require(not part.get("is_error"), "校验图读取被拒，停止")
                if not opened or part["tool_use_id"] != opened:
                    continue
                blocks = part.get("content")
                image = isinstance(blocks, list) and any(b["type"] == "image" for b in blocks)
    recognized = not extra and readable(expected, answer, image)
    return dict(
        actions=actions,
        event=opened,
        image=image,
        extra=extra,
        recognized=recognized,
        result="校验图可辨认" if recognized else "未目视",
    )
