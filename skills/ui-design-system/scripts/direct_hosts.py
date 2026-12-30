"""管理获授权的可选技能入口或用户级前端路由。默认只显示变更范围。"""

import argparse
from pathlib import Path

from project_routes import plan
from review_transfer import require

SCOPE = """## 已有前端页面的实测和修复

用户要开发或修改实际网页，或检查现有页面的排版、手机适配、遮挡、横向滚动、截图及改后效果时，先加载 `ui-design-system`，再按其入口执行。包括“这个页面挤吗”“手机上能看全吗”等口语。只问包名、启动命令、构建配置、非页面问题或仅讨论方案时不触发。明确的用户限制和项目专用流程优先。未安装则说明，不能自行安装。"""


ENTRY = "responsive-web-layout-check-and-fix"


def entry_changes(home, hosts):
    """仅新增可选的发现入口。不替换已有技能，不写宿主指令。"""
    content = (Path(__file__).resolve().parents[1] / "assets" / (ENTRY + ".md")).read_bytes()
    edits = []
    for host in hosts:
        base = home / (".agents" if host == "codex" else ".claude") / "skills"
        target = base / ENTRY / "SKILL.md"
        require(
            base.is_dir() and not base.is_symlink() and not base.parent.is_symlink(),
            "需要实际的个人技能目录",
        )
        require((base / "ui-design-system" / "SKILL.md").is_file(), "主技能未安装")
        require(not target.parent.is_symlink() and not target.is_symlink(), "入口存在链接冲突")
        if target.parent.exists():
            require(
                target.is_file() and target.read_bytes() == content, "已有同名目录或人工修改，不覆盖"
            )
        else:
            edits.append((target, None, content))
    return edits


def user_rule(host):
    if host == "codex":
        return (
            SCOPE
            + """
第一项操作单独读技能列表中 ui-design-system 的 SKILL.md。对可信应用的普通页面实测，直接从应用目录运行该技能的 auto_page.py，不要另写浏览器程序。读本批 brief.json 的 R、G 约束，用 view_image 逐张看代表图，按文件名给出观察。修改后用 --recheck 同条件复验。只读检查不改源码。指定验收材料走技能的交接流程，不重拍。"""
        )
    return (
        SCOPE
        + """
第一个工具单独用 Skill 调用 ui-design-system，等返回后才执行其他操作。对可信应用的首页实测，第二个工具只用 Bash 逐字执行技能给出的 Claude Code 固定采集命令，独立一次，不先列目录、读源码或拼接命令。其他路由按技能通用入口和正常权限执行。若权限被拒，本轮立即说明未采集并结束，禁止改用其他路径、查看设置或搜旧截图。指定验收材料按交接流程执行。校验图、前端截图、brief.json 或 receipt.json 的单独复核也先加载同一技能。只给校验图时只用一次 Read 读取原路径，不能看清就只答未目视，禁止使用 Bash、复制、查找、解析或重试。"""
    )


def changes(home, hosts):
    edits = []
    for host in hosts:
        path = home / (".codex/AGENTS.md" if host == "codex" else ".claude/CLAUDE.md")
        require(path.is_file() and not path.parent.is_symlink(), "只增量维护已有用户指令")
        before, after = plan(path, user_rule(host))
        require(user_rule(host) in after.decode().replace("\r\n", "\n"), "已有导入指令，不能安全追加")
        edits.append((path, before, after))
    return [(p, old, new) for p, old, new in edits if old != new]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--user-route", choices=["codex", "claude"], action="append", default=[])
    p.add_argument(
        "--entry",
        choices=["codex", "claude"],
        action="append",
        default=[],
        help="只新增响应式检查入口，不写用户路由",
    )
    p.add_argument("--apply", action="store_true")
    args = p.parse_args()
    if args.user_route and args.entry:
        p.error("分开处理技能入口与用户路由")
    edits = (
        entry_changes(Path.home(), dict.fromkeys(args.entry))
        if args.entry
        else changes(Path.home(), dict.fromkeys(args.user_route))
    )
    for path, before, after in edits:
        print("更新" if args.apply else "待更新", path)
        if args.apply and before is None:
            path.parent.mkdir()
            with path.open("xb") as file:
                file.write(after)
        elif args.apply:
            require(
                not path.is_symlink() and path.stat().st_nlink == 1 and path.read_bytes() == before,
                "文件已变化，停止写入",
            )
            path.write_bytes(after)
