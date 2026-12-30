"""一次配置一个页面，原样传递自然语言请求。只接受操作者在命令行授权的修复程序。"""

import argparse
import json
import re
import secrets
import subprocess
import sys
from pathlib import Path

from native_review import claude_turn, codex_turn, probe
from project_routes import imports_agents
from review_cycle import guide_roots, contains, read_path
from review_transfer import load, require, unique, write
from verify_shots import digest


def receive(lines, app, host, ticket):
    main = seen = False
    answer = ""
    pending = {}
    events = []
    for line in lines:
        msg = json.loads(line)
        if host == "codex":
            item = msg["item"]
            if item["type"] == "agent_message":
                answer = item["text"]
                continue
            require(
                item["type"] == "command_execution" and item["exit_code"] == 0, "请求阶段出现额外操作"
            )
            path = read_path(item["command"])
            output = item["aggregated_output"]
            events.append(dict(id=item["id"], tool="cat", file=str(path)))
            if (
                not main
                and path.parts[-2:] == ("ui-design-system", "SKILL.md")
                and "name: ui-design-system" in output
                and "前端设计系统与视觉验收" in output
            ):
                main = True
            elif (
                main and not seen and app / path == app / "UI-REQUEST.json" and contains(output, ticket)
            ):
                seen = True
            else:
                raise ValueError("未按序读取主技能和请求")
        elif msg["type"] == "result" and not msg.get("is_error"):
            answer = msg["result"]
        elif msg["type"] in ("assistant", "user"):
            content = msg["message"]["content"]
            for block in content if isinstance(content, list) else []:
                if block["type"] == "tool_use":
                    name, data = block["name"], block["input"]
                    require(
                        not pending
                        and not seen
                        and (
                            (not main and name == "Skill" and data["skill"] == "ui-design-system")
                            or (
                                name == "Read"
                                and main
                                and Path(data["file_path"]) == app / "UI-REQUEST.json"
                            )
                        ),
                        "意图判断阶段只允许先加载主技能再读请求",
                    )
                    events.append(
                        dict(id=block["id"], tool=name, file=data.get("skill") or data.get("file_path"))
                    )
                    pending[block["id"]] = name
                elif block["type"] == "tool_result":
                    require(not block.get("is_error"), "宿主拒绝或读取失败")
                    if pending.pop(block["tool_use_id"]) == "Skill":
                        main = True
                    else:
                        data = block["content"]
                        seen = contains(
                            data if isinstance(data, str) else "".join(x.get("text", "") for x in data),
                            ticket,
                        )
    require(main and seen and not pending, "缺少主技能或请求读取证据")
    result = json.loads(re.sub(r"^\s*```(?:json)?\s*|\s*```\s*$", "", answer), object_pairs_hook=unique)
    require(
        isinstance(result, dict)
        and set(result) == {"id", "intent"}
        and result["id"] == ticket["id"]
        and result["intent"] in ("review", "repair", "skip"),
        "请求错配或意图不明",
    )
    return dict(result, host=host, main=main, request=seen, events=events)


def intake(app, host, task):
    # 排斥并发和遗留请求。不得删除任何已有或改写的项目文件。
    path = app / "UI-REQUEST.json"
    ticket = {"task": task, "id": secrets.token_hex(10)}
    write(path, ticket)
    sha = digest(path)
    try:
        lines = (codex_turn if host == "codex" else claude_turn)(app, task)
        return receive(lines, app, host, ticket)
    finally:
        if not path.is_symlink() and path.is_file() and digest(path) == sha:
            path.unlink()


def options(profile):
    flags = []
    require({"target", "ready", "entry", "rule"} <= set(profile), "缺少预览、页面入口或依据")
    for key, value in profile.items():
        if key in ("target", "ready", "entry", "items", "resize-check", "sizes"):
            require(isinstance(value, str) and value.strip(), "页面参数不能为空")
            flags.append("--" + key + "=" + value)
        elif key in ("rule", "after-rule"):
            require(isinstance(value, list) and value, "需指定项目依据行")
            flags.extend("--" + key + "=" + s for s in value)
        elif key in ("align-left", "gutter"):
            require(
                isinstance(value, list)
                and len(value) == 2
                and all(isinstance(s, str) and not s.startswith("-") for s in value),
                "需两个选择器",
            )
            flags.extend(["--" + key, *value])
        elif key == "viewport-only" and value is True:
            flags.append("--viewport-only")
        else:
            raise ValueError("项目文件不允许命令、权限或未知字段")
    return flags


def ready(app, host):
    def instructions(name):
        path = app / name
        return path.read_text(encoding="utf-8") if path.is_file() and not path.is_symlink() else ""

    def connected(text):
        return "## 受托处理页面请求" in text and "UI-REQUEST.json" in text

    agents = instructions("AGENTS.md")
    if host == "codex":
        return connected(agents)
    claude = instructions("CLAUDE.md")
    return connected(claude) or (imports_agents(claude) and connected(agents))


def can_repair(task, intent):
    # 有只读要求时收窄权限，即便模型返回 repair 也不启动修改。
    deny = r"只读|仅?只(?:做)?(?:看|查|检查|审阅|复核|验收|评估)|仅(?:看|检查|审阅|复核)|(?:不|勿|别|禁止|无需|不要|不得).{0,6}(?:改|写|修复|动代码)|read[- ]?only|review only|(?:do not|never|don.t|no) (?:change|edit|modify|fix|write)"
    return intent == "repair" and not re.search(deny, task, re.I)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task")
    parser.add_argument("--host", choices=["codex", "claude"], required=True)
    parser.add_argument("--run-hosts", action="store_true", required=True)
    parser.add_argument("--profile", type=Path, default=Path("ui-review.json"))
    parser.add_argument("--skills-root", type=Path, action="append")
    parser.add_argument("--repair-program", type=Path)
    parser.add_argument("--probe-claude", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    app = Path.cwd()
    require(ready(app, args.host), "缺少项目入口，先核对 project_routes.py --intake")
    flags = options(load(args.profile))
    require(args.task.strip() and not args.task.startswith("-"), "需要普通页面请求")
    dest = args.output or Path(".ui-review-" + secrets.token_hex(5))
    require(
        len(dest.parts) == 1 and dest.name != ".." and not dest.exists() and not dest.is_symlink(),
        "需应用下新目录",
    )
    review = dest.with_name(dest.name + "-review")
    require(not review.exists() and not review.is_symlink(), "复核输出已存在")
    approval = None
    if args.repair_program:
        require(
            args.repair_program.is_absolute()
            and args.repair_program.is_file()
            and not args.repair_program.is_symlink(),
            "需可信程序绝对路径",
        )
        approval = digest(args.repair_program)
    result = intake(app, args.host, args.task)
    if result["intent"] == "skip":
        print("本次未启动页面验收")
        return
    if approval and can_repair(args.task, result["intent"]):
        require(approval == digest(args.repair_program), "修复程序发生变化")
        flags.extend(["--repair-program", str(args.repair_program)])
    dest.mkdir(mode=0o700)
    write(
        dest / "request.json",
        dict(result, task=args.task, repair_authorized="--repair-program" in flags),
    )
    if args.probe_claude:
        probe(app, dest)
    cmd = [
        sys.executable,
        "-B",
        str(Path(__file__).with_name("review_cycle.py")),
        review.name,
        "--run-hosts",
        "--retry-text",
        "--task",
        args.task,
        *(arg for root in (args.skills_root or guide_roots()) for arg in ("--skills-root", str(root))),
        *flags,
    ]
    # 启动时输出目录需全新，入口凭证和校验图保存在相邻目录。
    print("本轮输出", cmd[3], flush=True)
    subprocess.run(cmd, check=True)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, TypeError, KeyError, OSError, subprocess.SubprocessError) as exc:
        sys.exit(
            "请求未完成。" + (str(exc) if type(exc) is ValueError else "检查项目配置、宿主和运行记录。")
        )
