"""从工作目录发现应用，临时启动已有的本地前端工具并实拍。不执行项目安装或自由脚本。"""

import argparse
import contextlib
import importlib.util
import json
import os
import re
import signal
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from detect_frontend_stack import metadata, read
from native_review import evidence
from review_cycle import guide_roots, capture, changes, check_inputs, expand, representatives, stage
from review_transfer import load, require, transfer, write
from verify_shots import compare, verify

SIZES = "390x884,768x1024,1280x1024"


def engine(app):
    pkg = metadata(app, "package.json")
    deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
    dev = pkg.get("scripts", {}).get("dev", "")
    if "vitepress" in deps and any(
        re.fullmatch(r"vitepress dev(?: \.)?", pkg.get("scripts", {}).get(k, "").strip())
        for k in ("dev", "docs:dev")
    ):
        return "vitepress"
    for key in ["next", "astro", "vite"]:
        if key in deps and re.search(r"(?:^|\s)" + key + r"(?:\s|$)", dev):
            return key
    if "vite" in deps and (app / "index.html").is_file():
        return "vite"
    return None


def discover(start):
    start = start.resolve(strict=True)
    for parent in (start, *start.parents):
        if engine(parent):
            return parent
        if (parent / ".git").exists():
            break
    candidates = []
    for folder in [start, start / "apps", start / "packages"]:
        if folder.is_symlink() or not folder.is_dir():
            continue
        for child in folder.iterdir():
            if (
                child.name.startswith(".")
                or child.name in ("dist", "build", "node_modules", "vendor")
                or child.is_symlink()
            ):
                continue
            if child.is_dir() and engine(child):
                candidates.append(child)
    require(len(candidates) == 1, "没有唯一可预览的应用，请从任务涉及的应用目录运行")
    return candidates[0]


def route_path(value):
    require(
        re.fullmatch(r"/[\w./#-]*", value)
        and "//" not in value
        and ".." not in value
        and value.count("#") <= 1,
        "只接受本地页面路径，不带查询、凭据或外部地址",
    )
    return value


def local_module(app, source, ref):
    """只解析应用内部的相对导入和明确映射到 src 的 @ 别名。"""
    if ref.startswith("@/"):
        config = "\n".join(read(app, "vite.config." + ext) for ext in ("ts", "js", "mjs", "mts"))
        if not re.search(r"""['"]@['"]\s*:\s*[^\n]*['"](?:\./)?src/?['"]""", config):
            return None
        base = app / "src" / ref[2:]
    elif ref.startswith("."):
        base = (app / source).parent / ref
    else:
        return None
    for ext in (
        "",
        ".jsx",
        ".tsx",
        ".js",
        ".ts",
        ".vue",
        "/index.jsx",
        "/index.tsx",
        "/index.js",
        "/index.ts",
    ):
        file = Path(str(base) + ext).resolve()
        if (
            app in file.parents
            and file.suffix in (".jsx", ".tsx", ".js", ".ts", ".vue")
            and file.is_file()
        ):
            return file.relative_to(app).as_posix()


def vite_views(app, entry, key):
    """入口外壳、明确的默认路由及直接布局组件。不要收集其他页面。"""
    imports_re = r"""\bimport\s+(\w+)\s+from\s*['"]([@.][\w./-]+)['"]"""

    def components(src):
        return {
            k: path
            for k, ref in re.findall(imports_re, read(app, src))
            if (path := local_module(app, src, ref))
        }

    shell = components(entry).get("App")
    related = []
    if shell:
        related.append(shell)
        for name, source in components(shell).items():
            if re.search(r"<" + name + r"\b", read(app, shell)) and source.endswith(".vue"):
                related.append(source)
    router = next(
        (
            p
            for p in [
                "src/router.ts",
                "src/router.js",
                "src/router/index.ts",
                "src/router/index.js",
                "src/router/index.jsx",
                "src/router/index.tsx",
            ]
            if read(app, p)
        ),
        None,
    )
    if not router:
        return entry, related
    body = read(app, router)
    if not key:
        redirect = re.search(r"""path:\s*['"]/['"],\s*redirect:\s*['"]/([\w/-]+)['"]""", body)
        if redirect:
            key = redirect[1]
    for url, ref in re.findall(
        r"""path:\s*['"]/([\w/-]*)['"][^{}]*?import\(['"]([@.][\w/-]+\.vue)['"]\)""", body
    ):
        if url == key:
            page = local_module(app, router, ref)
            if page:
                return page, related
    if key and router.endswith(("jsx", "tsx")):
        match = re.search(
            r"""<Route\s+path=['"]/""" + re.escape(key) + r"""['"]\s+element=\{\s*<(\w+)\b""", body
        )
        if match and (page := components(router).get(match[1])):
            related.append(page)
    return entry, related


def profile(app, route):
    route = route_path(route)
    tool = engine(app)
    paths = []
    related = []
    if tool == "next":
        folder = next(
            (p for p in ("app", "src/app", "pages", "src/pages") if (app / p).is_dir()), "app"
        )

        def lookup(name):
            return next(
                (
                    f"{folder}/{name}.{ext}"
                    for ext in ("tsx", "jsx", "js", "ts")
                    if (app / f"{folder}/{name}.{ext}").is_file()
                ),
                None,
            )

        def page(url):
            key = url.split("#")[0].strip("/")
            return lookup("/".join(filter(None, [key, "page"]))) or lookup(key or "index")

        entry = page(route)
        redirect = re.search(
            r"""\bredirect\(\s*['"](/[^'"]*)['"]\s*\)""", read(app, entry) if entry else ""
        )
        if redirect:
            entry = page(route_path(redirect[1]))
        paths.append(lookup("layout") or lookup("_app"))
        if entry:
            layouts = [p for p in Path(entry).parents if Path(folder) in p.parents]
            for parent in reversed(layouts):
                paths.append(lookup(str(parent.relative_to(folder) / "layout")))
    elif tool == "vitepress":
        name = route.partition("#")[0].strip("/")
        options = [name + ".md", name + "/index.md"] if name else ["index.md"]
        entry = next((p for p in options if read(app, p)), None)
    elif tool == "astro":
        entry = "src/pages/" + (route.split("#")[0].strip("/") or "index") + ".astro"
    else:
        html = read(app, "index.html")
        candidates = re.findall(r"""<script\b[^>]*?\bsrc=['"]/?([\w./-]+\.[jt]sx?)['"]""", html)
        entry = next((p for p in candidates if read(app, p)), None)
        if not entry:
            entry = next(
                (
                    f"src/main.{ext}"
                    for ext in ["tsx", "ts", "jsx", "js"]
                    if (app / f"src/main.{ext}").is_file()
                ),
                None,
            )
        paths.append(entry)
        key = route.split("#")[-1].strip("/")
        if entry:
            entry, related = vite_views(app, entry, key)
            paths.extend(related)
    require(entry and read(app, entry), "缺少可核对的页面入口")
    paths.append(entry)
    styles = []
    for src in dict.fromkeys(paths):
        if not src:
            continue
        for ref in re.findall(
            r"""(?:\bimport\s*(?:[\w$]+\s+from\s*)?|href=)['"](\.?\.?/[\w./-]+\.(?:css|scss|less))['"]""",
            read(app, src),
        ):
            path = (app / src).parent / ref if ref.startswith(".") else app / ref[1:]
            if path.is_file() and app in path.resolve().parents:
                styles.append(str(path.resolve().relative_to(app)))
    rules = []
    for src in dict.fromkeys(["DESIGN.md", *styles, entry, *related]):
        path = app / src
        if path.is_symlink():
            raise ValueError("设计依据不能是符号链接")
        body = read(app, src)
        if not body.strip():
            continue
        lines = body.splitlines()
        if (
            tool != "vitepress"
            and (src == entry or src in related)
            and not re.search(r"<(?:template|style|main|header|section)|className=", body)
        ):
            continue
        start = next((i for i, x in enumerate(lines) if x.strip()), 0)
        if src == entry or src in related:
            start = next(
                (i for i, x in enumerate(lines) if "<style" in x or "<main" in x or "<header" in x),
                start,
            )
        end = min(len(lines), start + 20)
        if len("\n".join(lines[start:end])) <= 4096:
            rules.append(f"{src}:{start + 1}-{end}")
        if len(rules) >= 4:
            break
    # 入口文件的开头多为主题令牌，补充适用于手机的实际媒体规则。
    for src in reversed(styles):
        lines = read(app, src).splitlines()
        hits = [
            i for i, line in enumerate(lines) if re.search(r"@media.*max-width:\s*[3-8]\d\dpx", line)
        ]
        if not hits:
            continue
        start = hits[-1]
        end = min(len(lines), start + 26)
        while end > start and len("\n".join(lines[start:end])) > 1800:
            end -= 1
        if end > start + 1:
            rules.append(f"{src}:{start + 1}-{end}")
            break
    require(rules, "未找到项目设计规范、入口主题或组件布局依据")
    return dict(engine=tool, entry=entry, route=route, rules=rules, styles=styles)


@contextlib.contextmanager
def preview(app, tool, folder):
    exe = app / "node_modules" / ".bin" / tool
    require(exe.is_file() and os.access(exe, os.X_OK), "缺少项目已安装的 " + tool + "，没有自动安装")
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    host = "127.0.0.1"
    cmd = (
        [str(exe)]
        + ([] if tool == "vite" else ["dev"])
        + ["--hostname" if tool == "next" else "--host", host, "--port", str(port)]
    )
    if tool in ("vite", "vitepress"):
        cmd.append("--strictPort")
    elif tool == "astro":
        # 新版 CLI 在代理会话里会自行转入后台。使用本项目的公开 API 管理同一进程。
        cmd = [
            "node",
            "--input-type=module",
            "-e",
            """
            import {dev} from "astro";
            const port=Number(process.argv[1]);
            const server=await dev({server:{host:'127.0.0.1',port,open:false}});
            if (server.address.port!==port) {await server.stop(); process.exit(1);}
            process.once('SIGTERM',async()=>{await server.stop();process.exit(0);});
        """,
            str(port),
        ]
    with (folder / "preview.log").open("x") as log:
        proc = subprocess.Popen(
            cmd,
            cwd=app,
            stdin=subprocess.DEVNULL,
            stdout=log,
            stderr=subprocess.STDOUT,
            start_new_session=True,
            env=dict(
                os.environ, BROWSER="none", NEXT_TELEMETRY_DISABLED="1", ASTRO_TELEMETRY_DISABLED="1"
            ),
        )
        try:
            for _ in range(300):
                require(proc.poll() is None, "预览提前退出，检查 preview.log")
                try:
                    with socket.create_connection((host, port), timeout=0.2):
                        break
                except OSError:
                    time.sleep(0.1)
            else:
                raise ValueError("本机预览启动超时")
            yield f"http://{host}:{port}"
            require(proc.poll() is None, "采集时预览中断")
        finally:
            with contextlib.suppress(ProcessLookupError):
                os.killpg(proc.pid, signal.SIGTERM)
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                with contextlib.suppress(ProcessLookupError):
                    os.killpg(proc.pid, signal.SIGKILL)
                proc.wait()


def runtime(script=None):
    if importlib.util.find_spec("playwright") and importlib.util.find_spec("playwright.sync_api"):
        return
    for base in os.get_exec_path():
        exe = Path(base) / "python3"
        if script and Path.cwd() in exe.resolve().parents:
            continue
        if (
            not exe.is_file()
            or exe.resolve() == Path(sys.executable).resolve()
            or not exe.is_absolute()
        ):
            continue
        if (
            subprocess.run(
                [str(exe), "-I", "-c", "import playwright.sync_api"], stderr=subprocess.DEVNULL
            ).returncode
            == 0
        ):
            if script:
                os.execv(str(exe), [str(exe), "-I", "-B", str(script)])
            os.execv(str(exe), [str(exe), "-B", str(Path(__file__).resolve()), *sys.argv[1:]])
    raise ValueError("当前 Python 环境没有 Playwright，未安装依赖")


def review_as_codex(opts, folder, brief, task):
    # 仅限 Claude 发起且使用者已同意本机跨宿主交接。不得递归发起其他会话。
    opts.task = task
    opts.retry_text = False
    opts.automatic = True
    opts.reply = folder / "reply.json"
    check_inputs(opts, brief)
    raw = stage(opts, folder, "reviewer", brief)
    check_inputs(opts, brief)
    reply = expand(brief, raw)
    proof = evidence(opts.folder, brief, reply, load(folder / "reviewer-events.json")["views"])
    write(folder / "evidence.json", proof)
    write(opts.reply, reply)
    for action in ("receive", "check"):
        opts.action = action
        transfer(opts)
    print("Codex 逐图反馈已核验，发起方不再开图，只读", opts.folder / "receipt.json", flush=True)


def observed_login(views):
    """只接受同一预览的固定登录路由，视口落点不一致时停止。"""
    routes = {v.get("loginRoute") for v in views}
    require(
        len(routes) == 1 and routes <= {None, "/login", "/#/login"}, "各视口登录落点不一致或无法核实"
    )
    return routes.pop()


def shoot(app, plan, folder, sizes=SIZES, task=None, *, calibration_first=False, skills_roots=()):
    with preview(app, plan["engine"], folder) as origin:
        opts = argparse.Namespace(
            app=app,
            target=origin + plan["route"],
            entry=plan["entry"],
            ready="body :is(h1,main,button,[role=main],article,nav,form,.login-page,.dashboard,h5):visible",
            sizes=sizes,
            skills_root=guide_roots(skills_roots),
            items=None,
            resize_check=None,
            gutter=None,
            align_left=None,
            viewport_only=True,
            sender="claude-code" if task else "local-capture",
            reviewer="codex" if task else "current-host",
            action="prepare",
            rule=plan["rules"],
            source=folder / "capture",
            folder=folder / "review",
            prompts=False,
        )
        opts.focus = plan.get("focus")
        if plan["engine"] == "vite" and plan["route"] == "/":
            candidate, _ = vite_views(app, plan["entry"], "login")
            if candidate.endswith(".vue") and candidate != plan["entry"]:
                opts.login_entry = candidate
        capture(opts, opts.source)
        report = load(opts.source / "report.json")
        require(
            all(
                not set(v["issues"]) & {"http-error", "page-error", "timeout", "browser-error"}
                for v in report["views"]
            ),
            "渲染错误，保留报告，不能确认目标内容",
        )
        landing = observed_login(report["views"])
        if landing and getattr(opts, "login_entry", None):
            actual = profile(app, landing)
            require(actual["entry"] == opts.login_entry, "登录页入口不一致")
            plan.update(actual, requested_route="/")
            opts.entry = plan["entry"]
            opts.rule = plan["rules"]
            print("首页重定向至登录页，仅核对", landing, opts.entry)
        transfer(opts)
    brief = load(opts.folder / "brief.json")
    write(folder / "project.json", dict(plan, app=str(app), sizes=sizes, origin=origin))
    print("采集目录", folder, flush=True)
    if task:
        review_as_codex(opts, folder, brief, task)
        return opts, brief
    if calibration_first:
        return opts, brief
    print(
        "先读取",
        opts.folder / "brief.json",
        "再逐张核对",
        *[(opts.folder / "originals" / x) for x in dict.fromkeys(representatives(brief).values())],
        flush=True,
    )
    return opts, brief


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--skills-root", type=Path, action="append", default=[])
    p.add_argument("route", nargs="?", default="/")
    p.add_argument("--focus", help="页面下方的目标区域选择器")
    p.add_argument("--sizes", default=SIZES)
    p.add_argument("--recheck", type=Path)
    p.add_argument(
        "--codex-review", metavar="TASK", help="仅在授权 Claude 交给 Codex 看图时传入原始任务"
    )
    p.add_argument(
        "--repair-css", action="store_true", help="已授权双宿主为当前任务生成一处样式数值修复并实拍复验"
    )
    args = p.parse_args()
    require(
        not args.repair_css or (args.codex_review and not args.recheck), "生成修复需独立的新双宿主任务"
    )

    runtime()
    app = discover(Path.cwd())
    previous = load(args.recheck / "project.json") if args.recheck else None
    plan = profile(app, previous["route"] if previous else args.route)
    plan["focus"] = previous.get("focus") if previous else args.focus
    if previous:
        require(
            all(previous[k] == plan[k] for k in ["engine", "entry", "route"])
            and previous["app"] == str(app),
            "复验应用或入口不同",
        )
    folder = Path(tempfile.mkdtemp(dir=app, prefix=".ui-check-"))
    print("预览任务", folder, flush=True)
    if args.codex_review is not None:
        require(args.codex_review.strip(), "需说明授权的复核请求")
    if previous:
        base = load(args.recheck / "review/brief.json")
        shots = verify(args.recheck / "capture", True)
        compare(args.recheck / "review/originals", shots)
        require(shots["screenshots"] == base["originals"], "基线材料变化")
    _, brief = shoot(
        app, plan, folder, previous["sizes"] if previous else args.sizes, args.codex_review, skills_roots=args.skills_root
    )
    if args.repair_css:
        from style_change import generate

        generate(app, folder, plan, args.codex_review)
        base = brief
        plan = profile(app, args.route)
        plan["focus"] = args.focus
        target = folder / "after"
        target.mkdir(mode=0o700)
        print("已按请求应用 CSS 修改，原始差异见", folder / "change.patch", flush=True)
        _, brief = shoot(app, plan, target, args.sizes, args.codex_review, skills_roots=args.skills_root)
    if args.repair_css or previous:
        delta = changes(base, brief)
        write(
            folder / "comparison.json", dict(before=base["batch"], after=brief["batch"], changes=delta)
        )
        print("前后变化", json.dumps(delta, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as e:
        sys.exit("未完成。" + str(e))
