"""本地临时夹具验证通用页面检查的错误路径，使用已有 Playwright 和 Chrome。"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class PreviewTest(unittest.TestCase):
    def run_case(self, content, code, reason, ready='main'):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            html = root / 'test.html'
            html.write_text('<!doctype html><meta charset="utf-8"><main>'+content+'</main>')
            tool = Path(__file__).resolve().parents[1] / 'scripts/inspect_page.py'
            out = root / 'check'
            args = [sys.executable, str(tool), str(html), str(out), '--ready', ready,
                    '--sizes', '390x884', '--timeout', '1500']
            result = subprocess.run(args, capture_output=True, text=True, timeout=25)
            self.assertEqual(result.returncode, code, result.stderr)
            data = json.loads((out/'report.json').read_text())
            self.assertEqual(data['views'][0]['issues'], reason)
            if code == 0:
                self.assertTrue((out/'390x884.png').is_file())
                self.assertEqual(data['review'], 'pending')

    def test_explicit_gutter(self):
        with tempfile.TemporaryDirectory() as root:
            app=Path(root)
            (app/'index.html').write_text('<style>body{margin:0}</style><main>login</main>')
            tool=Path(__file__).resolve().parents[1]/'scripts/inspect_page.py'
            result=subprocess.run([sys.executable,tool,app/'index.html',app/'shots','--ready','main',
                                   '--gutter','main','16','--sizes','390x884'],capture_output=True,text=True)
            self.assertEqual(result.returncode,1,result.stderr)
            row=json.loads((app/'shots/report.json').read_text())['views'][0]
            self.assertEqual(row['issues'],['insufficient-gutter'])
            self.assertEqual(row['gutters'],[0,0])

    def test_fixed_header(self):
        with tempfile.TemporaryDirectory() as root:
            app=Path(root)
            (app/'index.html').write_text('<header style="position:fixed;top:0;height:96px;width:100%">Header</header><div style="height:1100px"></div><main>Target</main><footer style="height:1500px"></footer>')
            tool=Path(__file__).resolve().parents[1]/'scripts/inspect_page.py'
            subprocess.run([sys.executable,tool,app/'index.html',app/'shots','--ready','main','--focus','main','--viewport-only','--sizes','390x884'],check=True,capture_output=True)
            row=json.loads((app/'shots/report.json').read_text())['views'][0]
            self.assertGreater(row['focusTop'],96)
            self.assertLess(row['focusTop'],800)

    def test_unresolved_component(self):
        with tempfile.TemporaryDirectory() as root:
            app=Path(root)
            (app/'index.html').write_text('<main><b-button>Search</b-button></main><script>console.warn("[Vue warn]: Failed to resolve component: b-button\\nprivate context")</script>')
            tool=Path(__file__).resolve().parents[1]/'scripts/inspect_page.py'
            subprocess.run([sys.executable,tool,app/'index.html',app/'shots','--ready','main','--sizes','390x884'],capture_output=True,text=True)
            row=json.loads((app/'shots/report.json').read_text())['views'][0]
            self.assertEqual(row['overflow'],0)
            self.assertEqual(row['controlCount'],0)
            self.assertEqual(row['unresolvedComponents'],1)
            self.assertIn('unresolved-component',row['issues'])
            self.assertNotIn('private context',str(row))

    def test_silent_custom_element(self):
        self.run_case('Menu<b-navbar-toggle></b-navbar-toggle><b-form-input></b-form-input>',1,['unresolved-component'])
        self.run_case('<b-button><button>Submit</button></b-button>',0,[])

    def test_font_metrics(self):
        with tempfile.TemporaryDirectory() as root:
            app=Path(root)
            (app/'index.html').write_text('<nav><a style="font-size:13px" href="#">Menu</a></nav><input style="width:40px" placeholder="example of a very very long placeholder">')
            tool=Path(__file__).resolve().parents[1]/'scripts/inspect_page.py'
            result=subprocess.run([sys.executable,tool,app/'index.html',app/'shots','--ready','nav','--sizes','390x884'],capture_output=True,text=True)
            row=json.loads((app/'shots/report.json').read_text())['views'][0]
            self.assertEqual(row['typography']['navigation'],[13])
            self.assertEqual(row['placeholderRisk'],1)
            self.assertNotIn('example of',str(row))

    def test_prepare_local_material(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            (root/'package.json').write_text('{"dependencies":{"react":"19.2.0","antd":"6.6.5"}}')
            (root/'main.tsx').write_text("import {Button} from 'antd'")
            guide=root/'guides/react'
            guide.mkdir(parents=True)
            (guide/'SKILL.md').write_text('---\nname: react\n---\n# React example')
            html=root/'demo.html'
            html.write_text('<main>Demo</main>')
            tools=Path(__file__).resolve().parents[1]/'scripts'
            out=root/'result'
            r=subprocess.run([sys.executable,tools/'inspect_page.py',html,out,'--ready','main',
                              '--sizes','390x884','--app',root,'--entry','main.tsx',
                              '--skills-root',guide.parent],capture_output=True,text=True,timeout=25)
            self.assertEqual(r.returncode,0,r.stderr)
            stack=json.loads((out/'stack.json').read_text())
            self.assertEqual(stack['routes'],{'react':'found'})
            self.assertIn('React example',stack['guides']['react']['body'])
            self.assertIn('ant-design-react',stack['excluded_routes'])
            self.assertEqual(json.loads((out/'shots.json').read_text())['review'],'pending')
            (out/'stack.json').write_text('{}')
            self.assertEqual(subprocess.run([sys.executable,tools/'verify_shots.py',out],capture_output=True).returncode,1)

    def test_rendered_items_without_text(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            html=root/'demo.html'
            html.write_text('<main style="display:grid;grid-template-columns:repeat(2,1fr)">'+
                            '<button>private</button>'*5+'<button hidden>private</button></main>')
            tool=Path(__file__).resolve().parents[1]/'scripts/inspect_page.py'
            for selector,expected in [('main button',0),('main .missing',1)]:
                out=root/str(expected)
                r=subprocess.run([sys.executable,tool,html,out,'--ready','main','--items',selector,
                                  '--sizes','390x884'],capture_output=True,text=True,timeout=25)
                self.assertEqual(r.returncode,expected,r.stderr)
                text=(out/'report.json').read_text()
                self.assertNotIn('private',text)
                record=json.loads(text)['views'][0]
                if expected:
                    self.assertIn('items-not-visible',record['issues'])
                else:
                    self.assertEqual(record['items'],{'count':5,'rows':[2,2,1]})

    def test_alignment(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            html=root/'demo.html'
            html.write_text('<style>@media(max-width:500px){nav{margin-left:8px}}</style>'
                            '<nav>Title</nav><main>Content</main><footer hidden>hidden</footer>')
            tools=Path(__file__).resolve().parents[1]/'scripts'
            out=root/'shots'
            run=subprocess.run([sys.executable,tools/'inspect_page.py',html,out,'--ready','main',
                                '--sizes','768x1024,390x884','--resize-check','main',
                                '--align-left','nav','main','--align-left','main','footer'],
                               capture_output=True,text=True,timeout=35)
            self.assertEqual(run.returncode,1,run.stderr)
            data=json.loads((out/'report.json').read_text())
            self.assertEqual(data['views'][0]['issues'],['alignment-unavailable'])
            for record in (data['views'][1],data['resize'][0]):
                self.assertEqual(record['leftEdges'],[[16,8],[8,None]])
                self.assertIn('left-mismatch',record['issues'])
                self.assertIn('alignment-unavailable',record['issues'])
            self.assertNotIn('footer',(out/'report.json').read_text())
            subprocess.run([sys.executable,tools/'verify_shots.py',out],check=True,capture_output=True)

    def test_review_packet(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            html = root/'demo.html'
            html.write_text('<main>Demo</main>')
            tools = Path(__file__).resolve().parents[1]/'scripts'
            out = root/'shots'
            subprocess.run([sys.executable,tools/'inspect_page.py',html,out,'--ready','main',
                            '--sizes','768x1024,390x884','--resize-check','main'],check=True,capture_output=True,timeout=35)
            original = (out/'report.json').read_text()
            report = json.loads(original)
            self.assertEqual(report['review'],'pending')
            def verify(ok):
                run=subprocess.run([sys.executable,tools/'verify_shots.py',out],capture_output=True,text=True)
                self.assertEqual(run.returncode,0 if ok else 1,run.stderr)
                if ok:
                    result=json.loads(run.stdout)
                    self.assertEqual(len(result['screenshots']),3)
                    self.assertEqual(result['review'],'pending')
            verify(True)
            for mode in ['views','resize']:
                partial=json.loads(original)
                partial[mode].pop()
                (out/'report.json').write_text(json.dumps(partial))
                verify(False)
            (out/'report.json').write_text(original)
            bad=json.loads(original)
            bad['views'][0]['issues']=['/private/path']
            (out/'report.json').write_text(json.dumps(bad))
            verify(False)
            (out/'report.json').write_text(original)
            export=root/'handoff'
            def deliver():
                return subprocess.run([sys.executable,tools/'verify_shots.py',out,'--handoff',export],
                                      text=True,capture_output=True)
            self.assertEqual(deliver().returncode,0)
            self.assertEqual(set(p.name for p in export.iterdir()),
                             {'shots.json','390x884.png','768x1024.png','resize-390x884.png'})
            self.assertEqual((export/'390x884.png').read_bytes(),(out/'390x884.png').read_bytes())
            self.assertEqual(deliver().returncode,1)
            def compare(code):
                run=subprocess.run([sys.executable,tools/'verify_shots.py',out,'--compare',export],
                                   capture_output=True,text=True)
                self.assertEqual(run.returncode,code,run.stderr)
            compare(0)
            (export/'extra.png').write_bytes(b'not in manifest')
            compare(1)
            (export/'extra.png').unlink()
            (export/'390x884.png').write_bytes((out/'768x1024.png').read_bytes())
            compare(1)
            shot=out/'390x884.png'
            saved=shot.read_bytes()
            shot.write_bytes((out/'768x1024.png').read_bytes())
            verify(False)
            shot.write_bytes(saved)
            report['views'][1]['screenshot']='../outside.png'
            (root/'outside.png').write_bytes(saved)
            (out/'report.json').write_text(json.dumps(report))
            verify(False)
            (out/'report.json').write_text(original)
            shot.unlink()
            shot.symlink_to(root/'outside.png')
            verify(False)
            shot.unlink()
            verify(False)

    def test_resize_detects_stale_layout(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            html=root/'test.html'
            html.write_text('<main>标题</main><script>document.querySelector("main").style.marginLeft=innerWidth>700?"150px":"0px"</script>')
            out=root/'proof'
            tool=Path(__file__).resolve().parents[1]/'scripts/inspect_page.py'
            result=subprocess.run([sys.executable,str(tool),str(html),str(out),'--ready','main','--sizes','1280x1024,390x884','--resize-check','main'],capture_output=True,text=True,timeout=30)
            self.assertEqual(result.returncode,1,result.stderr)
            data=json.loads((out/'report.json').read_text())
            self.assertEqual(data['views'][1]['issues'],[])
            self.assertIn('resize-mismatch',data['resize'][0]['issues'])
            self.assertTrue((out/'resize-390x884.png').is_file())

    def test_allowed_inner_scroll(self):
        self.run_case('<div style="overflow:auto"><table style="width:900px"><tr><td>1</td></tr></table></div>',0,[])

    def test_overflow(self):
        self.run_case('<div style="width:1000px">超宽</div>',1,['document-overflow'])

    def test_script_error(self):
        self.run_case('<script>throw Error("private")</script>出错',1,['page-error'])

    def test_missing_image(self):
        self.run_case('<img src="missing.png">',1,['broken-image'])

    def test_not_ready(self):
        self.run_case('加载中',1,['timeout'],'#finished')


if __name__ == '__main__':
    unittest.main()
