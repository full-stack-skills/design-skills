"""直接启动宿主时的路由、能力校验与最小权限边界。"""

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from auto_page import profile


class Direct(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.app = Path(folder.name).resolve()
        self.add("package.json", json.dumps(dict(dependencies=dict(vite="6.0.0"))))
        self.add("index.html", '<script src="/src/main.ts"></script>')
        self.add("src/main.ts", "import App from './App.vue'")
        self.add(
            "src/App.vue",
            '<template><Navbar/></template>\n<script>import Navbar from "./Navbar.vue"</script>',
        )
        self.add("src/Navbar.vue", "<template><nav>Help</nav></template>")

    def add(self, path, body):
        file = self.app / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(body)

    def test_vue_route_alias(self):
        self.add("vite.config.ts", "export default {alias:{'@':resolve(__dirname,'src')}}")
        self.add(
            "src/router/index.ts",
            """[{path:'/',redirect:'/main'}, {path:'/main',component:()=>import('@/views/Page.vue')}]""",
        )
        self.add("src/views/Page.vue", "<template><el-row /></template>\n<style>.card{gap:4px}</style>")
        self.assertEqual(profile(self.app, "/")["entry"], "src/views/Page.vue")

    def test_vue_shell(self):
        self.assertIn("src/Navbar.vue:", str(profile(self.app, "/")["rules"]))

    def test_react_login(self):
        self.add("src/main.ts", "import App from './App'")
        self.add("src/App.jsx", "import Router from './router'")
        self.add(
            "src/router/index.jsx",
            """import Login from '../components/Login'
<Route path="/login" element={<Login />} />""",
        )
        self.add(
            "src/components/Login/index.jsx", "import './index.css'\nreturn <div className='login'/>"
        )
        self.add("src/components/Login/index.css", ".login { padding: 8px }")
        self.assertIn("src/components/Login/index.css", profile(self.app, "/login")["styles"])

    def test_cold_load(self):
        from inspect_page import interrupted_scripts

        local = dict(type="script", failure="net::ERR_ABORTED", status=None, local=True)
        view = dict(issues=["resource-error"], failedResources=[local])
        self.assertTrue(interrupted_scripts(view))
        for bad in [
            dict(local, local=False),
            dict(local, type="font"),
            dict(local, status=500),
            dict(local, failure="net::ERR_FAILED"),
        ]:
            self.assertFalse(interrupted_scripts(dict(view, failedResources=[local, bad])))
        self.assertFalse(interrupted_scripts(dict(view, issues=["page-error", "resource-error"])))
        self.assertFalse(interrupted_scripts(dict(view, failedResources=[])))

    def test_capture_only(self):
        from claude_capture import main

        for v in [["--repair-css"], ["--codex-review", "hello"], ["--help"], ["/other"]]:
            with self.assertRaises(ValueError):
                main(v)

    def test_optional_entry(self):
        from direct_hosts import ENTRY, entry_changes

        for host, folder in [("codex", ".agents"), ("claude", ".claude")]:
            self.add(folder + "/skills/ui-design-system/SKILL.md", "---\nname: ui-design-system\n---")
            target, old, new = entry_changes(self.app, [host])[0]
            self.assertFalse(target.exists())
            self.assertIsNone(old)
            self.assertIn("ui-design-system", new.decode())
            self.add(folder + "/skills/" + ENTRY + "/SKILL.md", new.decode())
            self.assertEqual(entry_changes(self.app, [host]), [])
            target.write_text("unrelated")
            with self.assertRaises(ValueError):
                entry_changes(self.app, [host])

    def test_explicit_routing(self):
        from direct_hosts import changes

        self.assertNotIn("allowed-tools:", (ROOT / "SKILL.md").read_text())
        self.assertEqual(changes(self.app, []), [])
        self.add(".claude/CLAUDE.md", "之前的规则\n")
        target, before, after = changes(self.app, ["claude"])[0]
        self.assertTrue(after.startswith(before))
        self.assertEqual(target.read_bytes(), before)
        target.write_bytes(after)
        self.assertEqual(changes(self.app, ["claude"]), [])
        target.write_bytes(after.replace(b"ui-design-system`", b"edited`"))
        with self.assertRaises(ValueError):
            changes(self.app, ["claude"])


if __name__ == "__main__":
    unittest.main()
