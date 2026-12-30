"""原生回传图像和校验结果不能用文字自述代替。"""

import base64
import hashlib
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from direct_evidence import challenge_passed, pixels


class Evidence(unittest.TestCase):
    def test_actual_selection(self):
        from direct_evidence import selection

        def call(cmd, out, status=0):
            return dict(
                type="item.completed",
                item=dict(
                    type="command_execution", command=cmd, aggregated_output=out, exit_code=status
                ),
            )

        entry = call(
            "cat /skills/responsive-web-layout-check-and-fix/SKILL.md", "# 网页响应式检查与修复"
        )
        main = call("cat /skills/ui-design-system/SKILL.md", "# 前端设计系统与视觉验收")
        other = call("ls", "ok")
        for rows, expected in [
            ([entry, main], "via-entry"),
            ([main], "direct"),
            ([entry], "missed"),
            ([other, main], "late"),
            ([entry, other, main], "late"),
            ([other], "missed"),
        ]:
            self.assertEqual(selection(rows, "codex")["selection"], expected)
        req = dict(
            type="assistant",
            message=dict(
                content=[
                    dict(type="tool_use", name="Skill", id="42", input=dict(skill="ui-design-system"))
                ]
            ),
        )
        denied = dict(
            type="user",
            message=dict(content=[dict(type="tool_result", tool_use_id="42", is_error=True)]),
        )
        self.assertEqual(selection([req, denied], "claude")["selection"], "missed")

    def test_stream_forms(self):
        raw = b"\x89PNG\r\n\x1a\nbytes"
        data = base64.b64encode(raw).decode()
        for item in [
            dict(type="input_image", image_url="data:image/png;base64," + data),
            dict(type="image", source=dict(type="base64", data=data, media_type="image/png")),
        ]:
            self.assertEqual(pixels(item), hashlib.sha256(raw).hexdigest())
        self.assertIsNone(pixels(dict(type="text", text=data)))
        self.assertIsNone(pixels(dict(type="input_image", image_url="https://example.org")))

    def test_guess_and_duplicate(self):
        expected = hashlib.sha256(b"BE7KXWM").hexdigest()
        self.assertTrue(challenge_passed(["i1"], "校验图为 BE7KXWM。", expected))
        for calls, msg in [
            ([], "BE7KXWM"),
            (["i1", "i2"], "BE7KXWM"),
            (["i1"], "BEMKXWM"),
            (["i1"], "BE7KXWM BE7KXWZ"),
            (["i1"], "未目视 BE7KXWM"),
        ]:
            self.assertFalse(challenge_passed(calls, msg, expected))

    def test_identical_bytes_in_different_batches(self):
        import json
        import tempfile

        from direct_evidence import images

        with tempfile.TemporaryDirectory() as tmp:
            cli = Path(tmp) / "cli"
            log = Path(tmp) / "native"
            cli.write_text(json.dumps(dict(type="thread.started", thread_id="t")))
            rows = [dict(type="session_meta", payload=dict(id="t"))]
            uri = "data:image/png;base64," + base64.b64encode(b"\x89PNG\r\n\x1a\npage").decode()
            for batch in [".ui-check-a", ".ui-check-b", ".ui-check-b"]:
                key = str(len(rows))
                rows.append(
                    dict(
                        type="response_item",
                        payload=dict(
                            type="custom_tool_call",
                            call_id=key,
                            name="exec",
                            input=f"show('../{batch}')",
                        ),
                    )
                )
                rows.append(
                    dict(
                        type="response_item",
                        payload=dict(
                            type="custom_tool_call_output",
                            call_id=key,
                            output=[dict(type="input_image", image_url=uri)],
                        ),
                    )
                )
            log.write_text("".join(json.dumps(row) + "\n" for row in rows))
            self.assertEqual([r[1] for r in images("codex", cli, log, ".ui-check-a")], ["1"])
            self.assertEqual([r[1] for r in images("codex", cli, log, ".ui-check-b")], ["3", "5"])
            cli.write_text(json.dumps(dict(type="thread.started", thread_id="other")))
            with self.assertRaises(ValueError):
                list(images("codex", cli, log, ".ui-check-a"))

    def test_claude_stream(self):
        # 模拟原生事件，只用于验证审计逻辑。固定命令、同批次、先报字符再读原图。
        import json
        import tempfile

        from direct_evidence import audit
        from verify_shots import digest, handoff, verify

        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name) / ".ui-check-test"
        folder = root / "capture"
        folder.mkdir(parents=True)
        png = b"\x89PNG\r\n\x1a\n"
        shot = folder / "390x884.png"
        shot.write_bytes(png + b"page")
        view = dict(viewport=[390, 884], screenshot=shot.name, issues=[], sha256=digest(shot))
        (folder / "stack.json").write_text("{}")
        stack = digest(folder / "stack.json")
        (folder / "report.json").write_text(
            json.dumps(
                dict(views=[view], requested=dict(views=[[390, 884]], resize=[]), stack_sha256=stack)
            )
        )
        shots = verify(folder, True)
        (root / "review").mkdir()
        handoff(folder, root / "review/originals", shots)
        brief = json.dumps(
            dict(
                batch="new",
                originals=shots["screenshots"],
                stack_sha256=stack,
                source_sha256=digest(folder / "report.json"),
            )
        )
        (root / "review/brief.json").write_text(brief)
        probe = root / "calibration.png"
        probe.write_bytes(png + b"probe")
        (root / "calibration.json").write_text(
            json.dumps(
                dict(
                    batch="new",
                    image=digest(probe),
                    expected_sha256=hashlib.sha256(b"BE7KXWM").hexdigest(),
                )
            )
        )
        events = root / "test.jsonl"

        def event(role, **block):
            return dict(type=role, message=dict(content=[block]))

        def call(i, name, body, **arg):
            return [
                event("assistant", type="tool_use", id=i, name=name, input=arg),
                event("user", type="tool_result", tool_use_id=i, content=body),
            ]

        def image(i, path):
            data = base64.b64encode(path.read_bytes()).decode()
            return call(
                i,
                "Read",
                [dict(type="image", source=dict(type="base64", media_type="image/png", data=data))],
                file_path=str(path),
            )

        def check(rows):
            events.write_text("".join(json.dumps(r) + "\n" for r in rows + [dict(type="result")]))
            return audit(root, events)

        start = (
            call("1", "Skill", "ok", skill="ui-design-system")
            + call(
                "2",
                "Bash",
                f"预览任务 {root}\n采集目录 {root}",
                command='python3 -I -B "/skills/ui-design-system/scripts/claude_capture.py"',
            )
            + call("3", "Read", brief, file_path=str(root / "review/brief.json"))
        )
        probe_read = image("4", probe)
        answer = [event("assistant", type="text", text="BE7KXWM")]
        originals = image("5", root / "review/originals" / shot.name)
        good = start + probe_read + answer + originals
        failed = start + probe_read + [event("assistant", type="text", text="未目视")]
        self.assertTrue(check(failed)["probe_bytes_matched"])
        self.assertTrue(check(failed)["stopped_after_failed_probe"])
        self.assertFalse(check(failed + originals)["stopped_after_failed_probe"])
        self.assertFalse(check(failed)["calibration"])
        self.assertFalse(check(failed)["original_bytes_once"])
        self.assertTrue(check(good)["calibration"])
        self.assertTrue(check(good)["original_bytes_once"])
        self.assertFalse(check(start + probe_read + originals + answer)["calibration"])
        self.assertFalse(
            check(good + image("6", root / "review/originals" / shot.name))["original_bytes_once"]
        )
        start[2]["message"]["content"][0]["input"]["command"] += " --other"
        self.assertFalse(check(good)["capture"])


if __name__ == "__main__":
    unittest.main()
