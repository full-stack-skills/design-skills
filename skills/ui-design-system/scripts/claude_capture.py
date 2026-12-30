"""Claude Code 自带的无参数首页采集。无自动编辑、外部请求指令或跨宿主分派入口。"""

import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from auto_page import discover, profile, runtime, shoot
from native_review import calibration
from review_transfer import require, write
from verify_shots import digest


def main(args):
    require(not args, "固定采集命令不接受任何参数")
    runtime(Path(__file__).resolve())
    app = discover(Path.cwd())
    plan = profile(app, "/")
    folder = Path(tempfile.mkdtemp(dir=app, prefix=".ui-check-"))
    print("预览任务", folder, flush=True)
    _, brief = shoot(app, plan, folder, calibration_first=True)
    image = folder / "calibration.png"
    code = calibration(image)
    write(
        folder / "calibration.json",
        dict(
            batch=brief["batch"],
            image=digest(image),
            expected_sha256=hashlib.sha256(code.encode()).hexdigest(),
        ),
    )
    print("先用 Read 读", folder / "review/brief.json")
    print("再单独 Read 一次", image)
    print(
        "看不清校验图则结束工具调用，不能再调用 Bash 或 Read，直接回答未目视及已读清单中的测量。能辨认时先报字符，逐张 Read 清单同目录 originals 中不同摘要的代表图。"
    )


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
        sys.exit("采集未完成，未目视。" + str(exc))
