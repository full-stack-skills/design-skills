"""离线检查预览发布内容及安装目录边界。"""
import hashlib
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[1] / "skills"
ROOT = SKILLS / "ui-design-preview/assets/device-preview"


class PreviewDistribution(unittest.TestCase):
    def test_static_bundle(self):
        actual = {p.relative_to(ROOT).as_posix() for p in (ROOT / "assets").glob("main-*")}
        linked = set()
        for entry in ("review.html", "index.html"):
            linked.update(re.findall(r'assets/main-[\w-]+\.(?:js|css)', (ROOT / entry).read_text()))
        self.assertTrue(linked)
        self.assertEqual(actual, linked)
        manifest = (ROOT / "SHA256SUMS").read_text().splitlines()
        self.assertIn("frontend/src/device_presets.json", [s.split("  ")[1] for s in manifest])
        for row in manifest:
            digest, path = row.split("  ", 1)
            self.assertEqual(hashlib.sha256((ROOT / path).read_bytes()).hexdigest(), digest, path)

    def test_verifier_options(self):
        cli = subprocess.check_output([sys.executable, str(ROOT / "frontend/verify_antd.py"),
                                       "--help"], text=True)
        for option in ("--channel", "--output", "--executable"):
            self.assertIn(option, cli)
