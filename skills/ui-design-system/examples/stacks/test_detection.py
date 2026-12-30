import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

DETECT = Path(__file__).resolve().parents[2] / 'scripts/detect_frontend_stack.py'


class Detection(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def put(self, path, data):
        p = self.root / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(data if isinstance(data, str) else json.dumps(data))
        return p

    def scan(self, deps, *args):
        self.put('package.json', {'dependencies': deps})
        result = subprocess.check_output([sys.executable, DETECT, self.root, *args], text=True)
        return json.loads(result)

    def test_global_component_registration(self):
        self.put('src/main.js',"import ElementPlus from 'element-plus'\napp.use(ElementPlus)")
        self.put('src/Login.vue','<template><el-input /></template>')
        deps={'vue':'3.5.24','element-plus':'2.13.0','@smallwei/avue':'3.7.4'}
        data=self.scan(deps,'--entry','src/Login.vue')
        self.assertIn('vue-3-element-plus',data['routes'])
        self.assertFalse(data['packages']['element-plus']['direct_import'])
        self.assertNotIn('avue',data['routes'])
        self.put('src/main.js',"import ElementPlus from 'element-plus'")
        self.assertNotIn('vue-3-element-plus',self.scan(deps,'--entry','src/Login.vue')['routes'])

    def test_next_not_dev_vite(self):
        self.put('app/page.tsx',"import Link from 'next/link'")
        data=self.scan({'react':'19.2.6','next':'16.2.6','vite':'8.0.13'},'--entry','app/page.tsx')
        self.assertIn('react-nextjs',data['routes'])
        self.assertNotIn('build-vite',data['routes'])

    def test_entry(self):
        self.put('app.vue', """<script>import './table'</script>""")
        self.put('table.ts', """import {ElButton} from 'element-plus'""")
        self.put('package-lock.json',{'packages':{'node_modules/element-plus':{'version':'2.14.10'}}})
        self.put('skills/vue-3-element-plus/SKILL.md','---\nname: vue-3-element-plus\n---')
        x=self.scan({'element-plus':'^2','vant':'4.10.2'},'--entry','app.vue','--skills-root',str(self.root/'skills'))
        self.assertEqual(x['packages']['element-plus']['resolved'],'2.14.10')
        self.assertEqual(x['routes'],{'vue-3-element-plus':'found'})

    def test_compat(self):
        self.assertTrue(self.scan({'vue':'3.5.0','bootstrap-vue':'2.23.0'})['warnings'])
        self.assertFalse(self.scan({'vue':'3.5.0','bootstrap-vue-next':'1.5.1'})['warnings'])

    def test_conflict(self):
        self.put('node_modules/antd/package.json',{'version':'5.29.3'})
        self.put('package-lock.json',{'packages':{'node_modules/antd':{'version':'4.24.16'}}})
        x=self.scan({'antd':'^4.0.0'})
        self.assertTrue(x['warnings'])
        self.assertNotIn('ant-design-react',x['routes'])

    def test_version(self):
        self.assertEqual(self.scan({'antd':'4.24.16'})['routes']['ant-design-react'],'unverified')
        self.assertNotIn('ant-design-react',self.scan({'antd':'5.29.3'})['routes'])
        self.assertIsNone(self.scan({'vue':'^3.0.0'})['packages']['vue']['resolved'])

    def test_x(self):
        self.put('manifest.json', '{"uni-app-x":{}, "vueVersion":"3"}')
        self.put('uni_modules/uview-pro/package.json',{'version':'0.6.25'})
        x=self.scan({'vant':'4.10.2'},'--target','android')
        self.assertTrue(x['warnings'])
        self.assertNotIn('vue-3-vant',x['routes'])
        self.assertNotIn('uniappx-uview-pro',x['routes'])

    def test_vuex(self):
        self.assertNotIn('vue-2-vuex',self.scan({'vue':'3.5.22','vuex':'4.1.0'})['routes'])
        self.assertIn('vue-2-vuex',self.scan({'vue':'2.7.16','vuex':'3.6.2'})['routes'])

    def test_declared_lock(self):
        self.put('package.json',{'packageManager':'pnpm@10.20.0','devDependencies':{'vite':'^8.0.14'}})
        self.put('package-lock.json',{'packages':{'node_modules/vite':{'version':'8.0.14'}}})
        self.put('pnpm-lock.yaml',"importers:\n  .:\n    devDependencies:\n      vite:\n        specifier: ^8.0.14\n        version: 8.0.16\n")
        self.put('node_modules/vite/package.json',{'version':'8.0.16'})
        row=json.loads(subprocess.check_output([sys.executable,DETECT,self.root]))
        self.assertIn('build-vite',row['routes'])
        self.assertEqual(row['packages']['vite']['evidence']['lock'],'8.0.16')

    def test_pnpm(self):
        self.put('pnpm-lock.yaml',"""importers:
  .:
    dependencies:
      vue:
        specifier: ^3
        version: 3.5.22
  admin:
    dependencies:
      vue:
        version: 2.7.16
""")
        self.assertEqual(self.scan({'vue':'^3'})['packages']['vue']['resolved'],'3.5.22')

    def test_no_transitive(self):
        self.put('package-lock.json',{'packages':{'node_modules/vant':{'version':'4.10.2'}}})
        self.assertFalse(self.scan({})['packages'])

    def test_tauri(self):
        self.put('src-tauri/tauri.conf.json',{})
        self.assertIn('tauri',self.scan({})['routes'])

    def test_private(self):
        result=self.scan({'antd':'https://user:secret@example.org/private'})
        self.assertNotIn('secret',str(result))
        self.assertNotIn('ant-design-react',result['routes'])


    def test_page_scope(self):
        self.put('screen.js', '''import Avue from '@smallwei/avue'
const template='<avue-crud />' ''')
        x=self.scan({'pinia':'3.0.3','@smallwei/avue':'3.10.0'},'--entry','screen.js')
        self.assertEqual(set(x['routes']),{'avue','avue-crud'})

    def test_easycom(self):
        self.put('pages.json',{'easycom':{'custom':{'^u-(.*)':'uview-ui/components/u-$1/u-$1.vue'}}})
        self.put('manifest.json',{'vueVersion':'2'})
        self.put('index.vue','<template><u-button /></template>')
        x=self.scan({'uview-ui':'2.0.38'},'--entry','index.vue')
        self.assertIn('uniapp-uview',x['routes'])
        self.assertFalse(x['packages']['uview-ui']['direct_import'])

    def test_unresolved_and_wrong_major(self):
        self.assertNotIn('vue-3-element-plus',self.scan({'element-plus':'^2'})['routes'])
        self.assertNotIn('ant-design-vue',self.scan({'ant-design-vue':'1.7.8','vue':'2.7.16'})['routes'])
        self.assertNotIn('vue-pinia',self.scan({'pinia':'3.0.3','vue':'2.7.16'})['routes'])

    def test_wrong_target(self):
        x=self.scan({'vue':'3.5.22','vant':'4.10.2'},'--target','android')
        self.assertNotIn('vue-3-vant',x['routes'])

    def test_yarn(self):
        self.put('yarn.lock','"antd@^4.0.0":\n  version "4.24.16"\n')
        self.assertIn('ant-design-react', self.scan({'antd':'^4.0.0'})['routes'])


    def test_tauri_lock(self):
        self.put('src-tauri/tauri.conf.json',{})
        self.put('src-tauri/Cargo.lock','[[package]]\nname = "tauri"\nversion = "2.13.1"\n')
        self.assertEqual(self.scan({})['tauri_version'],'2.13.1')

    def test_multiple_locks(self):
        self.put('package-lock.json',{'packages':{'node_modules/antd':{'version':'4.24.16'}}})
        self.put('yarn.lock','"antd@^4":\n  version "4.24.15"\n')
        self.assertNotIn('ant-design-react', self.scan({'antd':'^4'})['routes'])

    def test_simple_range_conflict(self):
        self.put('node_modules/antd/package.json',{'version':'4.24.16'})
        x=self.scan({'antd':'^5'})
        self.assertNotIn('ant-design-react',x['routes'])
        self.assertTrue(x['warnings'])

    def test_missing_skill(self):
        self.assertEqual(self.scan({'antd':'4.24.16'},'--skills-root',str(self.root))['routes']['ant-design-react'],'not-found-in-roots')


    def test_vitepress(self):
        self.put('index.md',"---\nlayout: home\n---\n`import {Tag} from 'antd'`")
        data=self.scan({'vue':'3.5.24','vitepress':'1.6.4','antd':'4.24.16'},'--entry','index.md')
        self.assertEqual(set(data['routes']),{'vue-3'})
        self.assertEqual(data['packages']['vitepress']['resolved'],'1.6.4')

    def test_astro_bun(self):
        self.put('src/index.astro', "import Home from './Home.vue'")
        self.put('src/Home.vue', "import {ref} from 'vue'")
        self.put('bun.lock','{\n  "packages": {\n    "vue": ["vue@3.5.24", "", {}],\n  },\n}')
        self.put('package-lock.json',{'packages':{'node_modules/vue':{'version':'3.5.24'}}})
        x=self.scan({'astro':'7.3.1','vue':'^3.5.0'},'--entry','src/index.astro')
        self.assertIn('astro',x['packages'])
        self.assertIn('vue-3',x['routes'])
        self.assertTrue(x['warnings'])

    def test_bun_conflict(self):
        self.put('bun.lock','{\n "packages": {\n "vue": ["vue@2.7.1", "", {}],\n },\n}')
        self.put('package-lock.json',{'packages':{'node_modules/vue':{'version':'3.5.24'}}})
        x=self.scan({'vue':'^3.5.0'})
        self.assertIsNone(x['packages']['vue']['resolved'])
        self.assertNotIn('vue-3',x['routes'])

    def test_react_fallback(self):
        self.put('main.tsx',"import {Tag} from 'antd'")
        x=self.scan({'antd':'6.6.5','react':'19.2.0','vue':'3.5.24'},'--entry','main.tsx')
        self.assertEqual(set(x['routes']),{'react'})
        self.assertIn('react/SKILL.md', ' '.join(x['warnings']))

    def test_read_matched_guide_only(self):
        self.put('guides/react/SKILL.md','---\nname: react\n---\n# Current guide')
        self.put('guides/ant-design-react/SKILL.md','---\nname: ant-design-react\n---\n# Deprecated')
        self.put('src/main.tsx',"import {Button} from 'antd'")
        x=self.scan({'react':'19.2.0','antd':'6.6.5'},'--entry','src/main.tsx',
                    '--skills-root',str(self.root/'guides'),'--read-guides')
        self.assertEqual(set(x['guides']),{'react'})
        self.assertIn('# Current guide',x['guides']['react']['body'])
        self.assertNotIn('Deprecated',json.dumps(x))
        self.assertIn('ant-design-react',x['excluded_routes'])

    def test_guide_frontmatter_and_boundary(self):
        self.put('guides/react/SKILL.md','---\nname: other\n---\nname: react\nwrong')
        other=self.put('wrong.md','---\nname: react\n---\noutside')
        path=self.root/'guides/react/SKILL.md'
        def run():
            x=self.scan({'react':'19.2.0'},'--skills-root',str(self.root/'guides'),'--read-guides')
            self.assertEqual(x['guides'],{})
            self.assertEqual(x['routes']['react'],'not-found-in-roots')
        run()
        path.unlink()
        path.symlink_to(other)
        run()

    def test_version_conflict_blocks_component(self):
        self.put('node_modules/react/package.json',{'version':'19.2.0'})
        x=self.scan({'react':'18.2.0','antd':'4.24.16'})
        self.assertNotIn('ant-design-react',x['routes'])

    def test_vue_bootstrap_does_not_double_route(self):
        x=self.scan({'vue':'3.5.24','bootstrap-vue-next':'1.5.1','bootstrap':'5.3.8'})
        self.assertEqual(set(x['routes']),{'vue-3'})
        self.assertIn('vue-3-bootstrap',x['excluded_routes'])

    def test_no_guide_content_by_default(self):
        self.put('guides/react/SKILL.md','---\nname: react\n---\n# Body')
        x=self.scan({'react':'19.2.0'},'--skills-root',str(self.root/'guides'))
        self.assertEqual(x['routes']['react'],'found')
        self.assertNotIn('# Body',json.dumps(x))

    def test_non_web_fallback(self):
        self.put('App.uvue',"import {ref} from 'vue'")
        self.assertNotIn('vue-3',self.scan({'vue':'3.5.24'},'--entry','App.uvue')['routes'])


if __name__=='__main__':
    unittest.main()
