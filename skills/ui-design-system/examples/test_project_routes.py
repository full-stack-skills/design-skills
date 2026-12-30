"""验证两种项目指令的增量写入和冲突保护。"""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1]/'scripts/project_routes.py'


class Routes(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.a = self.root/'AGENTS.md'
        self.c = self.root/'CLAUDE.md'

    def check(self, *args, code=0):
        p = subprocess.run([sys.executable, SCRIPT, self.root, *args], capture_output=True, text=True)
        self.assertEqual(p.returncode, code, p.stderr)

    def test_idempotent(self):
        self.c.write_bytes(b'keep\r\n')
        self.check(code=1)
        self.assertFalse(self.a.exists())
        self.check('--apply')
        initial = [p.read_bytes() for p in (self.a,self.c)]
        self.check()
        self.check('--apply')
        self.assertEqual(initial,[p.read_bytes() for p in (self.a,self.c)])
        self.assertTrue(initial[1].startswith(b'keep\r\n'))
        self.assertIn('ui-design-system',self.a.read_text())

    def test_opt_in(self):
        self.a.write_text('# 本地笔记\n## 受托处理页面请求\n')
        self.check('--apply')
        self.assertNotIn('UI-REQUEST.json',self.a.read_text())
        base=self.a.read_bytes()
        self.check('--intake','--apply')
        self.check()
        self.assertIn('UI-REQUEST.json',self.a.read_text())
        self.check('--no-intake','--apply')
        self.assertEqual(base,self.a.read_bytes())

    def test_import(self):
        self.c.write_text('# Claude\n@AGENTS.md\n')
        self.check('--apply')
        self.check()
        self.assertEqual(self.c.read_text(),'# Claude\n@AGENTS.md\n')

    def test_host_entry(self):
        self.c.write_text('示例\n```md\n@AGENTS.md\n```\n')
        self.check('--apply')
        self.check()
        for path in (self.a,self.c):
            self.assertIn('Skill 工具',path.read_text())
            self.assertIn('Codex',path.read_text())
            self.assertIn('回读逐图反馈',path.read_text().split('Claude Code 第一个工具')[0])
            self.assertIn('brief.json',path.read_text())
            self.assertIn('receipt.json',path.read_text())
            self.assertIn('校验图与项目配色无关',path.read_text())
            self.assertIn('每张一次',path.read_text())
            self.assertIn('不得从 Git 状态',path.read_text())
            self.assertIn('不调用 Bash',path.read_text())

    def test_modified_rule(self):
        self.c.write_text('Claude rules\n')
        self.check('--apply')
        before = self.a.read_bytes()
        self.c.write_text(self.c.read_text().replace('`ui-design-system`','manual'))
        self.check('--apply',code=2)
        self.assertEqual(before,self.a.read_bytes())
        self.assertIn('manual',self.c.read_text())

    def test_symlink(self):
        (self.root/'other').write_text('keep')
        self.c.symlink_to('other')
        self.check('--apply',code=2)
        self.assertFalse(self.a.exists())
        self.assertEqual(self.c.read_text(),'keep')


if __name__ == '__main__':
    unittest.main()
