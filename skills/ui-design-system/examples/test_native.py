"""原生事件回归。合成事件不代表真实看图。"""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from native_review import evidence, readable
from verify_shots import digest


class Native(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name).resolve()
        (self.folder / "originals").mkdir()
        self.rows = {}
        self.events = []
        for i, name in enumerate(["390x884.png", "768x1024.png", "resize-390x884.png"]):
            path = self.folder / "originals" / name
            path.write_bytes(str(i % 2).encode())
            self.rows[name] = {"sha256": digest(path)}
            if i < 2:
                self.events.append({"id": str(i), "path": str(path), "turn": "same", "thread": "same"})
        self.brief = {"batch": "test", "originals": self.rows}
        self.reply = {"batch": "test", "observations": {n: n + " 标题清楚" for n in self.rows}}

    def test_proof(self):
        result = evidence(self.folder, self.brief, self.reply, self.events)
        self.assertEqual(result["resize-390x884.png"]["event"], "0")
        self.assertEqual(result["390x884.png"]["source"], "390x884.png")
        self.assertIn("标题清楚", result["390x884.png"]["observation"])

    def test_wrong_same_count(self):
        a, b = self.events
        for events in [
            [a, dict(a, id="2")],
            [a, dict(b, id="0")],
            [a, dict(b, path="/other/768x1024.png")],
            [a],
            [],
        ]:
            with self.assertRaises(ValueError):
                evidence(self.folder, self.brief, self.reply, events)

    def test_cross_turn(self):
        a, b = self.events
        with self.assertRaises(ValueError):
            evidence(self.folder, self.brief, self.reply, [dict(a, turn="a"), dict(b, turn="b")])

    def test_archived_paths(self):
        from verify_review import relocate

        old = Path("/old/round/before/review/originals")
        new = self.folder / "originals"
        item = {"path": str(old / "390x884.png"), "id": "1"}
        self.assertEqual(relocate(item, old, new)["path"], str(new / "390x884.png"))
        for name in [
            "/other/390x884.png",
            str(old / ("../390x884.png")),
            str(old / "folder/390x884.png"),
        ]:
            with self.assertRaises(ValueError):
                relocate(dict(item, path=name), old, new)

    def test_stale(self):
        with self.assertRaises(ValueError):
            evidence(self.folder, self.brief, dict(self.reply, batch="other"), self.events)
        (self.folder / "originals/390x884.png").write_bytes(b"new")
        with self.assertRaises(ValueError):
            evidence(self.folder, self.brief, self.reply, self.events)

    def test_native_probe(self):
        self.assertTrue(readable("ABCDE23", "ABCDE23", True))
        for text, image in [
            ("未目视", True),
            ("ABCDE23", False),
            ("ABCDE22", True),
            ("Unsupported Image", True),
        ]:
            self.assertFalse(readable("ABCDE23", text, image))

    def test_readonly(self):
        from review_project import can_repair

        for task in [
            "帮我修好，但别改代码",
            "只看一下",
            "只检查，不改。",
            "只读检查",
            "Review only",
            "do not edit",
        ]:
            self.assertFalse(can_repair(task, "repair"))
        self.assertTrue(can_repair("修好再测", "repair"))
        self.assertFalse(can_repair("修好再测", "review"))

    def test_project_entry(self):
        from review_project import ready

        agents = self.folder / "AGENTS.md"
        claude = self.folder / "CLAUDE.md"
        self.assertFalse(ready(self.folder, "codex"))
        agents.write_text("## 受托处理页面请求\nUI-REQUEST.json")
        self.assertTrue(ready(self.folder, "codex"))
        self.assertFalse(ready(self.folder, "claude"))
        claude.write_text("@AGENTS.md\n")
        self.assertTrue(ready(self.folder, "claude"))

    def test_profile(self):
        from review_project import options

        base = dict(
            target="http://localhost:5173/", ready="main", entry="src/App.vue", rule=["DESIGN.md:1-5"]
        )
        for key in ["repair-program", "resume", "run-hosts", "task"]:
            with self.assertRaises(ValueError):
                options({**base, key: "bad"})

    def test_intake(self):
        from review_project import receive

        ticket = {"task": "帮我看看", "id": "new"}

        def command(path, text):
            return json.dumps(
                dict(
                    item=dict(
                        type="command_execution",
                        id=path,
                        command="cat " + path,
                        exit_code=0,
                        aggregated_output=text,
                    )
                )
            )

        a = command(
            "/skills/ui-design-system/SKILL.md", "name: ui-design-system 前端设计系统与视觉验收"
        )
        b = command("UI-REQUEST.json", json.dumps(ticket))
        c = json.dumps(
            dict(item=dict(type="agent_message", text=json.dumps(dict(id="new", intent="review"))))
        )
        self.assertEqual(receive([a, b, c], self.folder, "codex", ticket)["intent"], "review")
        for lines in [[b, a, c], [a, c], [a, b, b, c], [a, b, c.replace("new", "old")]]:
            with self.assertRaises(ValueError):
                receive(lines, self.folder, "codex", ticket)

    def test_relative_probe_directory(self):
        from unittest.mock import patch
        import native_review

        try:
            import playwright.sync_api  # noqa: F401
        except ImportError:
            self.skipTest("需要 Playwright")
        import os

        # 宿主的 Read 返回绝对路径，即使用户为输出传入了相对目录。
        def call(app, prompt):
            self.assertIn("读取 " + str(self.folder / "calibration.png") + " 一次", prompt)
            return []

        with (
            patch.object(native_review, "claude_turn", call),
            patch("playwright.sync_api.sync_playwright") as pw,
        ):
            page = pw.return_value.__enter__.return_value.chromium.launch.return_value.new_page.return_value
            page.screenshot.side_effect = lambda path: path.write_bytes(b"test")
            native_review.probe(Path.cwd(), Path(os.path.relpath(self.folder)))

    def test_probe_events(self):
        from native_review import assess_probe

        target = self.folder / "test.png"
        use = dict(type="tool_use", id="image", name="Read", input=dict(file_path=str(target)))
        done = dict(type="tool_result", tool_use_id="image", content=[dict(type="image")])

        def stream(*parts):
            return [
                json.dumps(dict(type="assistant", message=dict(content=parts))),
                json.dumps(dict(type="result", result="ABCDE23")),
            ]

        self.assertTrue(assess_probe(stream(use, done), target, "ABCDE23")["recognized"])
        self.assertFalse(assess_probe(stream(use, done, use), target, "ABCDE23")["recognized"])
        with self.assertRaises(ValueError):
            assess_probe(stream(use, dict(done, is_error=True)), target, "ABCDE23")


if __name__ == "__main__":
    unittest.main()
