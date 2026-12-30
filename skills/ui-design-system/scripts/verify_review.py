"""离线核对已完成的双宿主复核快照。不会调用模型、启动浏览器或执行修复。"""

import argparse
from pathlib import Path
import sys

from native_review import evidence
from review_cycle import changes, expand, fingerprints, representatives, validated_stage
from review_transfer import load, require
from verify_shots import compare, digest, verify


def relocate(event, old, new):
    # 原始路径只作字符串比较，不访问归档中声明的本机路径。
    path = Path(event["path"])
    require(event["path"] == str(old / path.name) and path.name.endswith(".png"), "事件与原目录不符")
    return dict(event, path=str(new / path.name))


def audit(root):
    require(root.is_dir() and not root.is_symlink(), "需要完整的本地复核目录")
    result = load(root / "result.json")
    original = Path(load(root / "options.json")["output"])
    require(original.is_absolute(), "未记录原输出目录")
    rounds = {}
    for key in ("before", "after"):
        d = root / key
        if key == "after" and key not in result:
            require(not d.exists() and not (root / "repaired.json").exists(), "缺少复验结果")
            break
        require(
            d.is_dir() and not d.is_symlink() and not any(p.is_symlink() for p in d.rglob("*")),
            "归档目录无效",
        )
        record = load(root / (key + ".json"))
        require(record["files"] == fingerprints(d), "归档材料发生变化")
        folder = d / "review"
        brief = load(folder / "brief.json")
        rounds[key] = brief
        shots = verify(d / "capture", True)
        compare(folder / "originals", shots)
        require(
            record["batch"] == brief["batch"] == result[key]
            and record["representatives"] == representatives(brief)
            and brief["originals"] == shots["screenshots"]
            and brief["source_sha256"] == digest(d / "capture/report.json")
            and brief["stack_sha256"] == digest(d / "capture/stack.json"),
            "采集批次不符",
        )
        validated_stage(d, "sender", brief)
        full = expand(brief, validated_stage(d, "reviewer", brief))
        receipt = load(folder / "receipt.json")
        require(
            full == load(d / "reply.json") == receipt["feedback"]
            and receipt["brief_sha256"] == digest(folder / "brief.json"),
            "逐图回执不一致",
        )
        views = load(d / "reviewer-events.json")["views"]
        events = [relocate(e, original / key / "review/originals", folder / "originals") for e in views]
        require(evidence(folder, brief, full, events) == load(d / "evidence.json"), "逐图证据有误")
        text = validated_stage(d, "readback", brief)
        require(
            result["readback" if key == "before" else "recheck"] == text["summary"], "汇总与回读不一致"
        )
    if "after" in rounds:
        require(
            load(root / "repaired.json") == {"batch": result["before"]}
            and result["changes"] == changes(rounds["before"], rounds["after"]),
            "复验比较不符",
        )
    return rounds


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    try:
        for key, brief in audit(parser.parse_args().root).items():
            print(
                key,
                brief["batch"],
                "截图",
                len(brief["originals"]),
                "原生开图",
                len(set(representatives(brief).values())),
            )
    except (ValueError, OSError, KeyError, TypeError, AttributeError) as exc:
        sys.exit("核对失败。" + (str(exc) if type(exc) is ValueError else "请检查归档格式及文件完整性"))
