"""只读给定应用根目录。识别线索不能代替对实际路由和运行结果的核实。"""
import argparse
import json
from pathlib import Path
import re

ROUTES = {
    'next':'react-nextjs',
    'element-plus': 'vue-3-element-plus', '@layui/layui-vue': 'vue-3-layui',
    'ant-design-vue': 'ant-design-vue', 'vant': 'vue-3-vant',
    '@smallwei/avue': 'avue avue-form avue-crud', 'uview-ui': 'uniapp-uview',
    'uview-pro': 'vue-3-uview-pro', 'lime-echart': 'chart-lime-echart',
    '@qiun/ucharts': 'chart-ucharts uniapp-ucharts', 'qiun-data-charts': 'uniapp-ucharts',
    'electron': 'electron', 'ee-core': 'electron-egg',
    '@toolsetlink/upgradelink-api-typescript': 'electron-upgrade-link',
    '@tauri-apps/api': 'tauri', 'pinia': 'vue-pinia', 'sass': 'build-dart-sass',
    'vite': 'build-vite', 'antd': 'ant-design-react', 'vuex': 'vue-2-vuex',
    'antd-mobile': 'ant-design-mobile'
}
KNOWN = set(ROUTES) | set('vitepress astro @astrojs/vue tailwindcss vue react @vue/compat bootstrap bootstrap-vue bootstrap-vue-next element-ui echarts @ant-design/charts @dcloudio/uni-app uview-pro-x uview-plus'.split())
EXACT = re.compile(r'\d+\.\d+\.\d+(?:[-+][\w.-]+)?')
ENV = set('vitepress astro @astrojs/vue tailwindcss vue react @vue/compat vite sass electron ee-core @tauri-apps/api @dcloudio/uni-app'.split())


def read(root, name):
    p=(root/name).resolve()
    if root in p.parents and p.is_file() and p.stat().st_size <= 16*1024*1024:
        return p.read_text(encoding='utf-8-sig')
    return ''


def metadata(root, name):
    raw=read(root,name)
    if not raw:
        return {}
    try:
        data=json.loads(raw)
    except ValueError:
        raise SystemExit(f'{name} 无法按 JSON 读取，请核实文件格式')
    return data if isinstance(data,dict) else {}


def imports(root, entry):
    """只跟随显式相对路径，不猜测自动导入和构建器别名。"""
    seen, result, todo=set(),set(),[(root/entry).resolve()]
    while todo and len(seen)<80:
        p=todo.pop()
        if p in seen or root not in p.parents:
            continue
        seen.add(p)
        source=read(root,p)
        for key in re.findall(r"""(?:\bfrom\s*|\bimport\s*(?:\(\s*)?|\brequire\(\s*)['"]([^'"]+)['"]""",source):
            if key.startswith('.'):
                base=p.parent/key
                for suffix in ('','.js','.ts','.jsx','.tsx','.vue','.uvue','.astro','/index.js','/index.ts'):
                    target=Path(str(base)+suffix).resolve()
                    if root in target.parents and target.is_file():
                        todo.append(target)
                        break
            for package in KNOWN:
                if key==package or key.startswith(package+'/') or '/uni_modules/'+package+'/' in key:
                    result.add(package)
    return result


def lock_versions(root, deps):
    prefer_pnpm=metadata(root,'package.json').get('packageManager','').startswith('pnpm@') and (root/'pnpm-lock.yaml').is_file()
    lock={} if prefer_pnpm else metadata(root,'package-lock.json')
    versions={}
    pnpm=read(root,'pnpm-lock.yaml')
    importer=re.search(r"(?ms)^  ['\"]?\.['\"]?:\s*\n(.*?)(?=^  \S|^\S|\Z)",pnpm)
    yarn='' if prefer_pnpm else read(root,'yarn.lock')
    for key,decl in deps.items():
        v=lock.get('packages',{}).get('node_modules/'+key,lock.get('dependencies',{}).get(key,{})).get('version')
        if not v and importer:
            match=re.search(r"(?m)^      ['\"]?"+re.escape(key)+r"""['"]?:\s*\n(?:        specifier: [^\n]*\n)?        version: ['"]?([^\s('"]+)""",importer[1])
            v=match[1] if match else None
        if not v and yarn:
            match=re.search(r"""(?m)^["']?"""+re.escape(key)+r"@(?:npm:)?"+re.escape(decl)+r"""["']?:\n  version:? ["']?([\w.+-]+)""",yarn)
            v=match[1] if match else None
        if v and EXACT.fullmatch(v):
            versions[key]=v
    return versions


def guide_in_roots(name, roots, include_body):
    """按调用方给出的根目录顺序查找，禁止跨目录链接与正文伪造 name。"""
    for folder in roots or ():
        try:
            root=folder.resolve()
            path=(root/name/'SKILL.md').resolve()
            if root not in path.parents or not path.is_file():
                continue
            with path.open(encoding='utf-8-sig') as f:
                heading=f.read(4096)
                match=re.match(r'---[ \t]*\n(.*?)\n---[ \t]*(?:\n|$)',heading,re.S)
                if not match or re.findall(r'(?m)^name:[ \t]*(\S+)[ \t]*$',match[1])!=[name]:
                    continue
                guide={'path':str(path)}
                if include_body:
                    body=heading[match.end():]+f.read(12001)
                    guide.update(body=body[:12000],truncated=len(body)>12000)
                return guide
        except (OSError, UnicodeError, RuntimeError):
            continue
    return None


def registered_components(root,page):
    """页面使用组件且入口实际注册时补全全局插件，保留直接导入的区别。"""
    result=set()
    markup=re.sub(r'<!--.*?-->','',page,flags=re.S)
    for main in ('src/main.js','src/main.ts','main.js','main.ts'):
        body=read(root,main)
        if not body:
            continue
        body=re.sub(r'/\*.*?\*/|//[^\n]*','',body,flags=re.S)
        for package,tag in [('element-plus',r'<el-'),('@layui/layui-vue',r'<lay-|class=["\x27]layui-'),
                            ('@smallwei/avue',r'<avue-'),('vant',r'<van-')]:
            match=re.search(r"""\bimport\s+(\w+)\s+from\s+['"]"""+re.escape(package)+r"""['"]""",body)
            if match and re.search(tag,markup,re.I) and re.search(r'\.use\(\s*'+match[1]+r'\s*[,)]',body):
                result.add(package)
    return result


def inspect(args):
    root=args.root.resolve()
    if not root.is_dir():
        raise SystemExit('需要应用根目录')
    if args.entry and not read(root,args.entry):
        raise SystemExit('入口缺失、为空、过大或位于目标目录之外')
    pkg=metadata(root,'package.json')
    deps={k:str(v) for section in ('devDependencies','dependencies') for k,v in pkg.get(section,{}).items() if k in KNOWN}
    docs=bool(args.entry and str(args.entry).endswith('.md') and 'vitepress' in deps)
    # Markdown 正文和代码围栏里可能列举任意框架，不按 JS 导入解析。
    source=imports(root,args.entry) if args.entry and not docs else set()
    page=read(root,args.entry) if args.entry else ''
    registered=registered_components(root,page) if str(args.entry).endswith('.vue') else set()
    easy=set()
    pages=read(root,'pages.json') or read(root,'src/pages.json')
    if re.search(r'<u-[a-z]',page) and 'easycom' in pages:
        for key in ('uview-ui','uview-pro','uview-plus'):
            if key+'/components/' in pages:
                easy.add(key)
    uni={}
    for key in ['uview-ui','uview-plus','uview-pro','uview-pro-x','lime-echart','qiun-data-charts']:
        for prefix in ('','src/'):
            v=metadata(root,prefix+'uni_modules/'+key+'/package.json').get('version')
            if v:
                uni[key]=v
    for key in source|easy|registered|set(uni):
        deps.setdefault(key,'')
    manifest=read(root,'manifest.json') or read(root,'src/manifest.json')
    x=bool(re.search(r'["\']uni-app-x["\']\s*:',manifest) or str(args.entry).endswith('.uvue') or (root/'App.uvue').exists() or (root/'src/App.uvue').exists())
    version_match=re.search(r'"vueVersion"\s*:\s*"?([23])',manifest)
    manifest_vue=version_match[1] if version_match else None
    tauri=any((root/f).is_file() for f in ['tauri.conf.json','src-tauri/tauri.conf.json'])
    tauri_version=None
    if tauri:
        cargo=read(root,'src-tauri/Cargo.lock') or read(root,'Cargo.lock')
        candidates=set(re.findall(r'(?m)^name = "tauri"\s+version = "([^"]+)"',cargo))
        if len(candidates)==1:
            tauri_version=candidates.pop()
    warnings=[]
    if tauri and not tauri_version:
        warnings.append('核对 Tauri Rust 依赖版本与 JS API。')
    if args.entry and not (docs or source or easy or registered):
        warnings.append('入口未解析到已知导入，核对插件注册、别名与自动组件。')
    lock_count=sum((root/f).is_file() for f in ('package-lock.json','pnpm-lock.yaml','yarn.lock','bun.lock','bun.lockb'))
    mixed_locks=lock_count>1
    # Bun 文本锁为 JSONC，仅提取直接包的版本。嵌套依赖和二进制锁需手工核对。
    bun={}
    for key,spec in re.findall(r'(?m)^\s*"([^"]+)":\s*\[\s*"([^"]+)"',read(root,'bun.lock')):
        if key in deps and spec.startswith(key+'@') and EXACT.fullmatch(spec[len(key)+1:]):
            bun[key]=spec[len(key)+1:]
    if mixed_locks:
        warnings.append('存在多个锁文件，核对当前包管理器。')
    locks=lock_versions(root,deps)
    packages,active,bad={},set(),set()
    for key,decl in sorted(deps.items()):
        installed=metadata(root,'node_modules/'+key+'/package.json').get('version','')
        chain={k:v for k,v in [('installed',installed),('uni_modules',uni.get(key,'')),('lock',locks.get(key,'')),('bun',bun.get(key,'')),('exact',decl)] if isinstance(v,str) and EXACT.fullmatch(v)}
        v=next(iter(chain.values()),None)
        agree=lock_count==2 and key in bun and locks.get(key)==bun[key]
        if mixed_locks and not agree and ('lock' in chain or 'bun' in chain) and not installed and key not in uni:
            bad.add(key)
            v=None
        if len(set(chain.values()))>1 or (v and re.fullmatch(r'[~^]\d+(?:\.\d+){0,2}',decl) and decl[1:].split('.')[0]!=v.split('.')[0]):
            warnings.append(key+' 版本证据冲突，先核对解析结果。')
            bad.add(key)
        used=(key=='next' and bool(re.search(r'(^|\s)next dev\b',pkg.get('scripts',{}).get('dev','')))) or not args.entry or key in source or key in easy or key in registered or key in ENV
        packages[key]={'evidence':chain,'resolved':v,'direct_import':key in source,'global_registration':key in registered,'easycom_candidate':key in easy,
                       'range':decl if re.fullmatch(r'[~^<>=\d.* |+-]+',decl) else None}
        if used:
            active.add(key)
            if not v:
                bad.add(key)
                warnings.append(key+' 精确版本未确定。')
    def major(k):
        return (packages.get(k,{}).get('resolved') or '').split('.')[0]
    def block(k,reason):
        if k in active:
            warnings.append(k+' '+reason)
            bad.add(k)
    vue=major('vue') or manifest_vue
    if manifest_vue and manifest_vue!=vue:
        warnings.append('manifest 和 vue 依赖主版本冲突。')
        bad.add('vue')
    if vue=='3':
        block('element-ui','仅按 Vue 2 旧项目处理。')
        block('bootstrap-vue','核对 @vue/compat 迁移构建，不等于 BootstrapVueNext。')
        block('uview-ui','核对 Vue 2 项目与具体分支。')
    if vue=='2':
        for name in ('element-plus','bootstrap-vue-next','@layui/layui-vue','uview-pro','ant-design-vue','pinia'):
            block(name,'当前指南面向 Vue 3。')
    if major('ant-design-vue')=='1':
        block('ant-design-vue','当前专项针对 Vue 3。')
    if major('@smallwei/avue')=='3' and (vue=='2' or 'element-plus' in bad):
        block('@smallwei/avue','核对 Vue 与底层组件库。')
    if args.target in ('android','ios','harmony','mini'):
        for key in ('vant','antd','antd-mobile','bootstrap-vue-next','element-plus','@layui/layui-vue','@smallwei/avue','ant-design-vue'):
            block(key,'当前 Web 组件不能直接推断原生端支持。')
    if 'bootstrap-vue-next' in active:
        warnings.extend(['Bootstrap 版本需与 Next 核对。'] if 'bootstrap' in deps and major('bootstrap')!='5' else [])
    if 'antd' in active and major('antd')!='4':
        block('antd','排除面向 4.x 的组件专项。仅按 routes 读取匹配专项，并核对当前主题。')
    if x:
        for k in ('uview-pro','uview-ui','vant','uview-pro-x'):
            block(k,'核对 uni-app x 编译模式、端及授权。Web 验证不可外推。')
    if 'react' in bad:
        for key in ('antd','antd-mobile'):
            block(key,'React 版本证据不一致或未确定。')
    if 'vue' in bad:
        bad.update({'element-plus','@layui/layui-vue','ant-design-vue','vuex','pinia','vant','@smallwei/avue','uview-ui','uview-pro'})
    if major('vuex')!='3' or vue!='2':
        bad.add('vuex')
    if major('vant') not in ('3','4') or vue!='3':
        bad.add('vant')
    routes=set()
    for key in active-bad:
        routes.update(ROUTES.get(key,'').split())
    if 'next' in active - bad and ('next' in source or re.search(r'(^|\s)next dev\b',pkg.get('scripts',{}).get('dev',''))):
        routes.add('react-nextjs')
        routes.discard('build-vite')
    if args.entry and 'avue' in routes:
        for kind in ('form','crud'):
            if not re.search(r'<avue-?'+kind+r'\b',page,re.I):
                routes.discard('avue-'+kind)
    # 当库版本不匹配或缺少库专项时，按当前页面的真实依赖回到运行框架。
    if not x and args.target in ('web','desktop','unspecified'):
        used=source if args.entry else active
        if (('vue' in used) or (docs and 'vitepress' not in bad and vue=='3')) and 'vue' not in bad and vue in ('2','3') and not routes.intersection(
                {'vue-3-element-plus','vue-3-layui','vue-3-vant','ant-design-vue','avue'}):
            routes.add('vue-'+vue)
        if used.intersection({'react','antd','@ant-design/charts'}) and 'react' not in bad and major('react') and not routes.intersection(
                {'ant-design-react','ant-design-mobile'}):
            routes.add('react')
            if 'antd' in active and major('antd')!='4':
                warnings.append('当前页面回退到 React 基础专项。若状态为 found，读取已核实技能根目录下的 react/SKILL.md，再核对项目主题。')
    if tauri:
        routes.add('tauri')
    excluded={skill for key in active & bad for skill in ROUTES.get(key,'').split()}
    if 'bootstrap-vue-next' in active:
        excluded.add('vue-3-bootstrap')
    guides={}
    statuses={}
    for name in sorted(routes):
        guide=guide_in_roots(name,args.skills_root,args.read_guides)
        statuses[name]='found' if guide else ('not-found-in-roots' if args.skills_root else 'unverified')
        if guide and args.read_guides:
            guides[name]=guide
    result={'target':args.target,'uni_app_x':x,'manifest_vue':manifest_vue,'tauri':tauri,'tauri_version':tauri_version,'packages':packages,
            'routes':statuses,'excluded_routes':sorted(excluded-routes),'warnings':sorted(set(warnings))}
    if args.read_guides:
        result['guides']=guides
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('--entry',help='相对应用根的页面入口')
    parser.add_argument('--target',default='unspecified',choices=['web','h5','android','ios','harmony','mini','desktop','unspecified'])
    parser.add_argument('--skills-root',action='append',type=Path)
    parser.add_argument('--read-guides',action='store_true',help='附带匹配专项正文，须指定受信任的 --skills-root')
    args=parser.parse_args()
    if args.read_guides and not args.skills_root:
        parser.error('--read-guides 需要显式 --skills-root')
    print(json.dumps(inspect(args),ensure_ascii=False,indent=2))
