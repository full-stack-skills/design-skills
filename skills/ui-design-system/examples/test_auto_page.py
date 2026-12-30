"""免项目接入的入口回归。"""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from auto_page import discover, profile, route_path


class Auto(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.base = Path(t.name).resolve()

    def app(self, name, engine="vite"):
        p = self.base / name
        (p / "src").mkdir(parents=True)
        (p / "package.json").write_text(
            json.dumps(dict(dependencies={engine: "1.0.0"}, scripts={"dev": engine + " dev"}))
        )
        (p / "index.html").write_text('<script type="module" src="/src/main.ts"></script>')
        (p / "src/main.ts").write_text("import './real.css'")
        (p / "src/real.css").write_text(":root { --space: 4px; }")
        (p / "src/style.css").write_text("not imported")
        return p

    def test_guide_roots(self):
        from auto_page import guide_roots
        from detect_frontend_stack import guide_in_roots
        custom, plugin, personal, shared = [self.base / x for x in ("custom","plugin","personal","shared")]
        for root in (custom, plugin, personal, shared):
            (root / "react").mkdir(parents=True)
            (root / "react/SKILL.md").write_text("---\nname: react\n---\n" + root.name)
        roots = guide_roots([custom, custom, self.base / "missing"], plugin, [personal,shared])
        self.assertEqual(roots, [custom, plugin, personal, shared])
        self.assertEqual(guide_in_roots("react", roots, True)["body"], "custom")
        (custom / "react/SKILL.md").unlink()
        (custom / "react/SKILL.md").symlink_to(shared / "react/SKILL.md")
        self.assertEqual(guide_in_roots("react", roots, True)["body"], "plugin")
        self.assertEqual(guide_roots([], plugin, [personal,shared]), [plugin, personal, shared])

    def test_nearest_and_import(self):
        p = self.app("client")
        self.assertEqual(discover(p / "src"), p)
        self.assertEqual(discover(self.base), p)
        opts = profile(p, "/")
        self.assertEqual(opts["entry"], "src/main.ts")
        self.assertIn("src/real.css:1-1", opts["rules"])
        (p / "DESIGN.md").write_text("# 设计\n左右留白至少 16px")
        self.assertTrue(profile(p, "/")["rules"][0].startswith("DESIGN.md:"))

    def test_docs(self):
        p = self.app("docs", "vitepress")
        (p / "package.json").write_text(
            json.dumps(
                {
                    "scripts": {"docs:dev": "vitepress dev"},
                    "devDependencies": {"vitepress": "1.6.4", "vue": "3.5.24"},
                }
            )
        )
        (p / "index.md").write_text("---\nlayout: home\nhero:\n  name: App\n---")
        plan = profile(p, "/")
        self.assertEqual(plan["engine"], "vitepress")
        self.assertEqual(plan["entry"], "index.md")
        self.assertTrue(plan["rules"][0].startswith("index.md:"))
        with self.assertRaises(ValueError):
            profile(p, "/missing")

    def test_module_css(self):
        p = self.app("site", "next")
        (p / "app").mkdir()
        (p / "app/page.tsx").write_text(
            "import styles from './home.module.css'\nexport default function Page(){return <main/>}"
        )
        (p / "app/home.module.css").write_text(".hero{display:grid}")
        self.assertIn("app/home.module.css", profile(p, "/")["styles"])

    def test_observed_login(self):
        from auto_page import observed_login

        self.assertEqual(observed_login([{"loginRoute": "/#/login"}] * 3), "/#/login")
        self.assertIsNone(observed_login([{}]))
        for mixed in [[{}, {"loginRoute": "/login"}], [{"loginRoute": "https://example.com"}]]:
            with self.assertRaises(ValueError):
                observed_login(mixed)

    def test_many(self):
        self.app("first")
        self.app("second")
        with self.assertRaises(ValueError):
            discover(self.base)

    def test_unsafe(self):
        for path in [
            "//example.org",
            "/x?auth=data",
            "/../foo",
            "/x\\a",
            "https://a",
            "/%2e%2e",
            "javascript:a",
        ]:
            with self.assertRaises(ValueError):
                route_path(path)
        self.assertEqual(route_path("/#/login"), "/#/login")

    def test_next(self):
        p = self.app("client", "next")
        (p / "app/store").mkdir(parents=True)
        (p / "app/page.tsx").write_text("redirect('/store')")
        (p / "app/store/page.tsx").write_text("export default function Page() {}")
        (p / "app/layout.tsx").write_text("import './globals.css'")
        (p / "app/globals.css").write_text("main { padding: 2rem }")
        (p / "app/store/layout.tsx").write_text("import './store.css'")
        (p / "app/store/store.css").write_text(".store { padding: 2rem }")
        self.assertEqual(profile(p, "/")["entry"], "app/store/page.tsx")
        self.assertIn("app/store/store.css:1-1", profile(p, "/")["rules"])

    def test_symlink(self):
        p = self.app("client")
        (p / "DESIGN.md").symlink_to(p / "src/main.ts")
        with self.assertRaises(ValueError):
            profile(p, "/")

    def test_session_scope(self):
        from page_session import session_rule

        path = self.base / "CLAUDE.md"
        with self.assertRaises(RuntimeError):
            with session_rule(self.base, "claude", "temporary"):
                self.assertEqual(path.read_text(), "temporary")
                raise RuntimeError("timeout")
        self.assertFalse(path.exists())
        with session_rule(self.base, "claude", "temporary"):
            path.write_text("keep me")
        with self.assertRaises(ValueError):
            with session_rule(self.base, "claude", "new"):
                pass
        self.assertEqual(path.read_text(), "keep me")
        (self.base / "AGENTS.md").symlink_to(path)
        with self.assertRaises(ValueError):
            with session_rule(self.base, "codex", "new"):
                pass

    def test_claude_refusal(self):
        from page_session import validate_claude

        skill = dict(tool="Skill", id="s", skill="ui-design-system")
        bash = dict(tool="Bash", id="b", capture=True)
        for calls in ([], [skill], [skill, dict(id="s", error=False), bash, dict(id="b", error=True)]):
            with self.assertRaises(ValueError):
                validate_claude(calls, False)
        validate_claude(
            [skill, dict(id="s", error=False), bash, dict(id="b", error=False, captured=True)], False
        )

    def test_route_failure(self):
        from page_session import validate_codex

        # 单凭宿主回答和一次看图调用不能证明对应本轮清单。
        for items in [[], [dict(tool="skill", exit=0), dict(tool="view_image", path="previous.png")]]:
            with self.assertRaises(ValueError):
                validate_codex(self.base, items, set())

    def test_generated_css(self):
        from style_change import propose

        css = ".item { font-size: 11px; }"
        edit = {"before": "font-size: 11px", "after": "font-size: 14px"}
        self.assertEqual(propose(css, edit), ".item { font-size: 14px; }")
        self.assertEqual(propose(css, dict(edit, reason="按设计调整")), ".item { font-size: 14px; }")
        for invalid in [
            dict(edit, command="run"),
            dict(edit, after=None),
            dict(edit, after="font-size: 11.0px"),
            {"foo": "bar"},
        ]:
            with self.assertRaises(ValueError):
                propose(css, invalid)
        for new in [
            "color: red",
            "font-size: 100000px",
            "font-size: 11px",
            "font-size: 12px; display:none",
            "font-size: url(http://other)",
        ]:
            with self.assertRaises(ValueError):
                propose(css, dict(edit, after=new))
        for old in [css + css, "", "/* font-size: 11px */", "--font-size: 11px;"]:
            with self.assertRaises(ValueError):
                propose(old, edit)


if __name__ == "__main__":
    unittest.main()
