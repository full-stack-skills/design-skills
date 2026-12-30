"""自动化回归使用合成工具事件，不能作为真实宿主证据。"""

import json
import sys
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from review_cycle import (
    changes,
    events_of,
    expand,
    representatives,
    stage,
    validate_basis,
    validate_events,
    validate_text,
)


class Cycle(unittest.TestCase):
    def setUp(self):
        self.b = {
            "batch": "first",
            "reviewer": "codex",
            "rules": {"R1": {"body": "沿用原有组件间距和边界"}},
            "guides": {"G1": {"excerpt": "use react hooks"}},
            "originals": {
                "a.png": {"sha256": "a", "issues": ["left-mismatch"]},
                "b.png": {"sha256": "a", "issues": []},
                "c.png": {"sha256": "c", "issues": []},
            },
        }
        self.basis = {"R1": "沿用原有组件间距", "G1": "use react hooks"}
        self.reply = {
            "batch": "first",
            "reviewer": "codex",
            "basis": self.basis,
            "observations": {"a.png": "导航与标题未对齐", "c.png": "右侧按钮可见"},
        }

    def test_readback_requires_attribution(self):
        for summary in ("我已看图", "已收到", "未目视", "Codex 已复核"):
            with self.assertRaises(ValueError):
                validate_text(self.b, {"batch": "first", "basis": self.basis, "summary": summary})

    def test_matched_readback(self):
        reply = {
            "batch": "first",
            "basis": self.basis,
            "summary": "Codex 已逐图目视，本会话未目视。",
            "quotes": self.reply["observations"],
        }
        validate_text(self.b, reply, self.reply["observations"])
        for bad in [
            {"a.png": "导航与标题未对齐"},
            {"a.png": "右侧按钮可见", "c.png": "导航与标题未对齐"},
        ]:
            with self.assertRaises(ValueError):
                validate_text(self.b, dict(reply, quotes=bad), self.reply["observations"])

    def test_actual_tool_results_required(self):
        def msg(kind, **kw):
            return json.dumps({"type": "item.completed", "item": {"type": kind, **kw}})

        skill = msg(
            "command_execution",
            exit_code=0,
            command="cat /tmp/ui-design-system/SKILL.md",
            aggregated_output="name: ui-design-system\n前端设计系统与视觉验收",
        )
        brief = msg(
            "command_execution",
            exit_code=0,
            command="cat /tmp/brief.json",
            aggregated_output=json.dumps(self.b),
        )
        image = msg("tool_call", tool="view_image")
        for stream, valid in [
            ([skill, brief, image, image], True),
            ([brief, skill, image, image], False),
            ([skill, image, brief, image], False),
            ([skill, brief, image, image, image], False),
            ([skill, brief.replace("brief.json", "other.json"), image, image], False),
            ([msg("agent_message", text="已加载技能、规范与截图")], False),
        ]:
            e, _ = events_of(stream, "reviewer", Path("/tmp"), self.b)
            if valid:
                validate_events("reviewer", e, 2)
            else:
                with self.assertRaises(ValueError):
                    validate_events("reviewer", e, 2)

    def test_text_retry_once(self):
        with tempfile.TemporaryDirectory() as d, patch("review_cycle.run_host") as run:
            root = Path(d)
            events = {
                "main": True,
                "brief": True,
                "receipt": False,
                "images": 0,
                "unexpected": False,
                "exit": 0,
            }

            def invoke(*args):
                (root / "sender-events.json").write_text(
                    json.dumps(dict(events, order=run.call_count == 2))
                )
                if run.call_count == 1:
                    raise ValueError("加载顺序不符")
                return {
                    "batch": "first",
                    "basis": self.basis,
                    "summary": "Codex 负责目视，发起方未目视",
                }

            run.side_effect = invoke
            opts = Namespace(retry_text=True)
            stage(opts, root, "sender", self.b)
            stage(opts, root, "sender", self.b)
            self.assertEqual(run.call_count, 2)
            self.assertFalse(json.loads((root / "sender-initial.json").read_text())["order"])

    def test_no_duplicate_review_on_resume(self):
        with tempfile.TemporaryDirectory() as d, patch("review_cycle.run_host") as run:
            root = Path(d)
            (root / "reviewer-started.json").write_text('{"batch":"first"}')
            with self.assertRaises(ValueError):
                stage(Namespace(retry_text=True), root, "reviewer", self.b)
            run.assert_not_called()

    def test_refuse_text_retry_after_denial(self):
        with tempfile.TemporaryDirectory() as d, patch("review_cycle.run_host") as run:
            root = Path(d)
            (root / "sender-started.json").write_text('{"batch":"first"}')
            (root / "sender-events.json").write_text('{"unexpected":true}')
            with self.assertRaises(ValueError):
                stage(Namespace(retry_text=True), root, "sender", self.b)
            run.assert_not_called()

    def test_alias(self):
        self.assertEqual(
            representatives(self.b), {"a.png": "a.png", "b.png": "a.png", "c.png": "c.png"}
        )
        reply = expand(self.b, self.reply)
        self.assertIn("a.png", reply["observations"]["b.png"])
        self.assertEqual(self.b["originals"]["b.png"]["issues"], [])
        self.assertNotIn("b.png", self.reply["observations"])

    def test_missing_and_unseen(self):
        for val in [
            {"a.png": "仅有一张"},
            {"a.png": "未目视", "c.png": "右侧按钮可见"},
            {"a.png": "只有占位符", "c.png": "右侧按钮可见"},
        ]:
            with self.assertRaises(ValueError):
                expand(self.b, dict(self.reply, observations=val))

    def test_basis(self):
        validate_basis(self.b, self.basis)
        for val in [
            {"R1": "沿用原有组件间距"},
            dict(self.basis, G1="已读全部规范"),
            dict(self.basis, R1="use react hooks"),
        ]:
            with self.assertRaises(ValueError):
                validate_basis(self.b, val)

    def test_events(self):
        good = {
            "main": True,
            "brief": True,
            "receipt": False,
            "images": 2,
            "order": True,
            "unexpected": False,
        }
        validate_events("reviewer", good, 2)
        for delta in [
            {"main": False},
            {"brief": False},
            {"images": 3},
            {"images": 1},
            {"order": False},
            {"unexpected": True},
        ]:
            with self.assertRaises(ValueError):
                validate_events("reviewer", dict(good, **delta), 2)
        with self.assertRaises(ValueError):
            validate_events("readback", dict(good, images=0), 2)
        with self.assertRaises(ValueError):
            validate_events("sender", good, 2)

    def test_compare(self):
        after = dict(
            self.b,
            batch="second",
            originals={**self.b["originals"], "a.png": {"sha256": "new", "issues": []}},
        )
        diff = changes(self.b, after)
        self.assertEqual(diff["a.png"]["resolved"], ["left-mismatch"])
        self.assertFalse(diff["b.png"]["changed"])
        for other in [self.b, dict(after, originals={})]:
            with self.assertRaises(ValueError):
                changes(self.b, other)


if __name__ == "__main__":
    unittest.main()
