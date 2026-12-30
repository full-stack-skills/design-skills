"""本地原图复核。工具只验证材料，不代替目视。"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from verify_shots import digest

TOOL=Path(__file__).resolve().parents[1]/'scripts/review_transfer.py'


class Transfer(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.app=Path(tmp.name)
        self.src=self.app/'shots'
        self.src.mkdir()
        self.target=self.app/'review'
        self.rule=self.app/'DESIGN.md'
        self.rule.write_text('不要导出本行\n间距使用现有主题\n')
        self.stack=self.src/'stack.json'
        self.stack.write_text(json.dumps({'routes':{'react':'found'},'packages':{'react':{'resolved':'19.2.0'}},
                  'guides':{'react':{'path':'/private/full/path','body':'React component convention'}}}))
        self.views=[]
        for w in (768,390):
            image=self.src/f'{w}x884.png'
            image.write_bytes(b'\x89PNG\r\n\x1a\n'+str(w).encode())
            self.views.append(dict(viewport=[w,884],screenshot=image.name,sha256=digest(image),issues=[]))
        self.report=self.src/'report.json'
        self.save()

    def save(self):
        self.report.write_text(json.dumps(dict(views=self.views,requested={'views':[v['viewport'] for v in self.views],
                                    'resize':[]},stack_sha256=digest(self.stack))))

    def cli(self,action,*args,ok=True,rule='DESIGN.md:2-2'):
        p=subprocess.run([sys.executable,'-B',TOOL,action,self.src,self.target,'--app',self.app,'--rule',rule,*args],
                         capture_output=True,text=True)
        self.assertEqual(p.returncode,0 if ok else 1,p.stderr)
        return p.stdout

    def prepare(self):
        self.cli('prepare')
        text=(self.target/'brief.json').read_text()
        self.assertIn('间距使用现有主题',text)
        self.assertIn('React component convention',text)
        self.assertNotIn('不要导出',text)
        self.assertNotIn('/private',text)
        return dict(batch=json.loads(text)['batch'],reviewer='codex',
                    basis={'R1':'沿用主题间距','G1':'React 组件职责清晰'},
                    observations={'768x884.png':'标题与左边栏错位','390x884.png':'首行靠左对齐'})

    def submit(self,reply,ok=True):
        path=self.app/'reply.json'
        path.write_text(json.dumps(reply) if isinstance(reply,dict) else reply)
        self.cli('receive','--reply',path,ok=ok)

    def test_roundtrip(self):
        reply=self.prepare()
        self.cli('check','--reply',self.app/'reply.json',ok=False)
        self.submit(reply)
        ready=json.loads(self.cli('check','--reply',self.app/'reply.json','--prompts'))
        self.assertIn('receipt.json',ready['readback'])
        receipt=self.target/'receipt.json'
        before=receipt.read_text()
        receipt.write_text(before.replace('首行靠左对齐','这是一条被替换的回复'))
        self.cli('check','--reply',self.app/'reply.json',ok=False)
        receipt.write_text(before)
        self.submit(reply,False)
        self.cli('prepare',ok=False)
        result=json.loads((self.target/'receipt.json').read_text())
        self.assertEqual(result['sender_visual'],'未目视')
        self.assertNotIn('passed',result)
        self.rule.write_text('changed\n不同版本')
        self.cli('check','--reply',self.app/'reply.json',ok=False)

    def test_scoped_requests(self):
        prompts=json.loads(self.cli('prepare','--prompts'))
        self.assertIn(str(self.target/'brief.json'),prompts['sender'])
        self.assertNotIn('originals/',prompts['sender'])
        self.assertIn(str(self.target/'originals'),prompts['reviewer'])
        self.assertNotIn('receipt.json',str(prompts))
        self.assertNotIn('间距使用现有主题',str(prompts))

    def test_invalid_opinions(self):
        reply=self.prepare()
        for change in [dict(reviewer='claude-code'),dict(batch='older'),dict(basis={'R1':'规范'}),
                       dict(observations={'390x884.png':'只有这张图'}),
                       dict(observations={**reply['observations'],'390x884.png':'未目视'}),
                       dict(observations={**reply['observations'],'768x884.png':'  '})]:
            self.submit({**reply,**change},False)
        self.submit('{"batch":"other",'+json.dumps(reply)[1:],False)
        self.assertFalse((self.target/'receipt.json').exists())

    def test_changed_images(self):
        reply=self.prepare()
        (self.target/'originals/390x884.png').write_bytes(b'changed')
        self.submit(reply,False)

    def test_scope(self):
        self.cli('prepare',ok=False,rule='../DESIGN.md:1-1')
        self.cli('prepare',ok=False,rule='DESIGN.md:2-6')
        (self.app/'link.md').symlink_to(self.rule)
        self.cli('prepare',ok=False,rule='link.md:2-2')
        self.assertFalse(self.target.exists())

    def test_missing_guide(self):
        self.stack.write_text('{"routes":{"react":"not-found-in-roots"},"guides":{}}')
        self.save()
        self.cli('prepare',ok=False)


if __name__=='__main__':
    unittest.main()
