"""对照随附的 Harness 运行时检查规格分流和局部修正说明。"""
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[1] / "skills"
HARNESS = SKILLS / "ui-design-harness"
SPEC = SKILLS / "ui-design-spec"


class DesignCorrectionTests(unittest.TestCase):
    def test_guides_distinguish_start_from_correction(self):
        catalog = json.loads((HARNESS / "profiles/catalog.json").read_text(encoding="utf-8"))
        profiles = [
            json.loads((HARNESS / "profiles" / entry["file"]).read_text(encoding="utf-8"))
            for entry in catalog["profiles"]
        ]
        startable = {p["id"] for p in profiles if p["entry_mode"] == "start"}
        spec = (SPEC / "SKILL.md").read_text(encoding="utf-8")
        line = next(line for line in spec.splitlines() if "新运行选择" in line)
        self.assertEqual(set(re.findall(r"`([a-z-]+)`", line.split("新运行选择", 1)[1])), startable)
        english = (HARNESS / "SKILL.en.md").read_text(encoding="utf-8")
        entries = english.split("The startable profiles are ", 1)[1].split(".", 1)[0]
        self.assertEqual(set(re.findall(r"`([a-z-]+)`", entries)), startable)

        for file in (SPEC / "SKILL.md", SPEC / "references/workflow.md",
                     HARNESS / "SKILL.md", HARNESS / "SKILL.en.md"):
            with self.subTest(file=file):
                row = next(line for line in file.read_text(encoding="utf-8").splitlines()
                           if "`design-correction`" in line)
                self.assertIn("`correct`", row)
                self.assertIn("`run_id`", row)

    def test_correction_resumes_original_run_with_unaffected_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            def call(operation, *args, expected=0):
                cmd = [sys.executable, str(HARNESS / "scripts/design_harness.py"),
                       operation, "--store", tmp, *args]
                proc = subprocess.run(cmd, check=False, capture_output=True, encoding="utf-8", timeout=15)
                self.assertEqual(proc.returncode, expected, proc.stdout + proc.stderr)
                return json.loads(proc.stdout or proc.stderr)

            scope = ["--product-id", "sample", "--product-version", "v1",
                     "--surface", "desktop-web", "--scope-type", "page", "--scope-id", "P07"]
            for op in ("start", "ensure-run"):
                rejected = call(op, *scope, "--profile", "design-correction", expected=2)
                self.assertEqual(rejected["error"], "ValidationError")
                self.assertIn("cannot start a new run", rejected["message"])
            run = call("start", *scope, "--profile", "product-to-ui")
            identity = ("--run-id", run["run_id"])

            def advance(stage):
                receipt = {"stage": stage, "status": "pass", "producer": "test",
                           "observed_result": f"fixture {stage}"}
                return call("resume", *identity, "--evidence-json", json.dumps(receipt))

            for stage in ("baseline", "behavior", "navigation", "task", "continuity", "candidate", "guard"):
                advance(stage)
            for name in ("sidebar", "unrelated"):
                artifact = {"artifact_id": name, "type": "render", "producer": "test",
                            "maturity": "candidate", "status": "valid", "location": f"{name}.png"}
                call("record-artifact", *identity, "--artifact-json", json.dumps(artifact))
            self.assertEqual(advance("approval-ready")["state"], "AWAITING_USER_APPROVAL")
            approved = call("approve", *identity, "--scope", "page:P07", "--actor", "fixture")
            self.assertEqual(approved["state"], "APPROVED")
            change = call("correct", *identity, "--affected-state", "NAVIGATION_READY",
                          "--reason", "sidebar hierarchy", "--artifact-id", "sidebar")
            self.assertEqual(change["decisions"], approved["decisions"])
            self.assertEqual({a["artifact_id"]: a["status"] for a in change["artifacts"]},
                             {"sidebar": "invalidated", "unrelated": "valid"})
            self.assertEqual(change["state"], "CORRECTION")
            valid = [item["stage"] for item in change["evidence"] if item["validity"] == "valid"]
            self.assertEqual(valid, ["baseline", "behavior"])
            resumed = advance("correction")
            self.assertEqual(resumed["run_id"], run["run_id"])
            self.assertEqual(resumed["profile"], run["profile"])
            self.assertEqual(resumed["state"], "BEHAVIOR_READY")
            self.assertEqual(advance("navigation")["state"], "NAVIGATION_READY")
            for stage in ("task", "continuity", "candidate", "guard"):
                advance(stage)
            ready = advance("approval-ready")
            self.assertEqual(ready["state"], "AWAITING_USER_APPROVAL")
            self.assertEqual(ready["decisions"], approved["decisions"])
            self.assertEqual(len(list((Path(tmp) / "runs").glob("*.json"))), 1)
