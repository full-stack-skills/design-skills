"""在已有 Playwright 环境运行截图回归，VISUAL_TEST_CHANNEL 可指定 chrome 或 msedge。"""
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "skills/ui-design-visual/scripts/verify.py"


class VisualVerifyTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.html = self.folder / "deck.html"
        self.captures = self.folder / "screenshots"

    def verify(self, *options):
        args = [sys.executable, str(SCRIPT), str(self.html), "--wait", "50", *options]
        if channel := os.getenv("VISUAL_TEST_CHANNEL"):
            args.extend(["--channel", channel])
        result = subprocess.run(args, cwd=self.folder, capture_output=True, text=True, timeout=60)
        self.assertNotIn("DEMO_SENTINEL", result.stdout + result.stderr)
        return result

    def test_each_viewport_keeps_each_slide(self):
        self.html.write_text("""<!doctype html><body>1<script>
        console.warn('DEMO_SENTINEL');
        document.onkeydown = e => { if (e.key === 'ArrowRight') {
          document.body.style.background = 'navy'; document.body.textContent = '2';
        } };
        </script>""", encoding="utf-8")
        sizes = ["390x884", "768x1024", "1280x1024"]
        result = self.verify("--viewports", ",".join(sizes), "--slides", "2")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(list(self.captures.glob("*.png"))), 6)
        for size in sizes:
            first, second = [(self.captures / f"deck-{size}-slide-0{i}.png").read_bytes()
                             for i in (1, 2)]
            self.assertNotEqual(first, second)
            for image in (first, second):
                self.assertEqual(struct.unpack(">II", image[16:24]),
                                 tuple(int(axis) * 2 for axis in size.split("x")))
            self.assertIn(f"{size} [warning]", result.stdout)

    def test_page_exception_preserves_single_viewport_naming(self):
        self.html.write_text('<script>throw Error("DEMO_SENTINEL")</script>', encoding="utf-8")
        result = self.verify("--slides", "1")
        self.assertEqual(result.returncode, 1)
        self.assertIn("1440x900 JavaScript", result.stdout)
        self.assertTrue((self.captures / "deck-slide-01.png").is_file())
