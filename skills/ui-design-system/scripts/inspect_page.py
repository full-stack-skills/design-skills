"""检查一个本地 HTML 或已授权的 HTTP(S) 预览。仅测量，不点击，不复用登录资料。"""
import argparse
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

from verify_shots import digest, verify


def sizes(value):
    result = []
    for item in value.split(','):
        if not re.fullmatch(r'[1-9]\d{1,3}x[1-9]\d{1,3}', item):
            raise argparse.ArgumentTypeError('视口格式示例 390x884,768x1024')
        width, height = map(int, item.split('x'))
        if (width, height) not in result:
            result.append((width, height))
    return result


def anchor_box(page, selector):
    anchor = page.locator(selector).first
    anchor.wait_for(state='visible')
    page.wait_for_function("document.fonts.status === 'loaded'")
    # 等布局过渡结束。动态内容用稳定的外壳元素做锚点。
    page.wait_for_timeout(400)
    return anchor.evaluate("""e => {
        const {x,y,width,height}=e.getBoundingClientRect();
        return [x,y,width,height].map(Math.round);
    }""")


def count_items(page, selector, record):
    """统计同行元素的顶部位置，不提取文字、属性或选择器。"""
    if not selector:
        return
    record['items']=page.locator(selector).evaluate_all("""elements => {
        const topEdges = elements.filter(e => {
            const style = getComputedStyle(e);
            const box = e.getBoundingClientRect();
            return box.width > 0 && box.height > 0 &&
                   style.visibility === 'visible' && Number(style.opacity) > 0;
        }).map(e => e.getBoundingClientRect().top).sort((a,b) => a-b);
        let top = -Infinity;
        const rows = [];
        for (const y of topEdges) {
            if (y-top > 2) { rows.push(0); top = y; }
            rows[rows.length-1]++;
        }
        return {count: topEdges.length, rows};
    }""")
    if not record['items']['count']:
        record['issues'].append('items-not-visible')


def measure_groups(page, args, record):
    count_items(page, args.items, record)
    if args.gutter:
        selector, minimum = args.gutter
        node = page.locator(selector)
        if node.count()!=1 or not node.is_visible():
            record['issues'].append('alignment-unavailable')
        else:
            record['gutters']=node.evaluate('''e => {
                const r=e.getBoundingClientRect()
                return [Math.round(r.left), Math.round(document.documentElement.clientWidth-r.right)]
            }''')
            if min(record['gutters']) < int(minimum):
                record['issues'].append('insufficient-gutter')
    if not args.align_left:
        return
    record['leftEdges']=page.evaluate("""pairs => {
        const edge = selector => {
            const visible = Array.from(document.querySelectorAll(selector)).filter(e => {
                const rect=e.getBoundingClientRect(), style=getComputedStyle(e);
                return rect.width && rect.height && style.visibility==='visible' && Number(style.opacity)>0;
            });
            return visible.length===1 ? Math.round(visible[0].getBoundingClientRect().left) : null;
        };
        return pairs.map(pair=>pair.map(edge));
    }""", args.align_left)
    for left,right in record['leftEdges']:
        if left is None or right is None:
            issue='alignment-unavailable'
        elif abs(left-right)>2:
            issue='left-mismatch'
        else:
            continue
        if issue not in record['issues']:
            record['issues'].append(issue)


def check_resize(browser, target, views, args):
    from playwright.sync_api import Error, TimeoutError
    width, height = args.sizes[0]
    page = browser.new_page(viewport={'width':width,'height':height}, device_scale_factor=1)
    page.set_default_timeout(args.timeout)
    results = []
    try:
        response = page.goto(target, wait_until='load')
        if response and response.status >= 400:
            return [{'issues':['http-error']}]
        page.locator(args.ready).first.wait_for(state='visible')
        anchor_box(page, args.resize_check)
        for view in views[1:]:
            w,h = view['viewport']
            item = {'viewport':[w,h], 'issues':[]}
            results.append(item)
            page.set_viewport_size({'width':w,'height':h})
            page.locator(args.ready).first.wait_for(state='visible')
            box = anchor_box(page, args.resize_check)
            item['anchor'] = box
            item['fresh'] = view.get('anchor')
            if not item['fresh'] or any(abs(a-b)>2 for a,b in zip(box,item['fresh'])):
                item['issues'].append('resize-mismatch')
            if page.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth"):
                item['issues'].append('document-overflow')
            measure_groups(page, args, item)
            name = f'resize-{w}x{h}.png'
            page.screenshot(path=args.output/name, full_page=not args.viewport_only,
                            animations='disabled', timeout=args.timeout)
            item.update(screenshot=name, sha256=digest(args.output/name))
    except (TimeoutError, Error) as error:
        results.append({'issues':['timeout' if isinstance(error,TimeoutError) else 'browser-error']})
    finally:
        page.close()
    return results


def inspect(browser, url, width, height, args):
    from playwright.sync_api import Error, TimeoutError
    page = browser.new_page(viewport={'width': width, 'height': height}, device_scale_factor=1)
    page.set_default_timeout(args.timeout)
    issues = []
    entry = {'viewport': [width, height], 'issues': issues}
    page.on('pageerror', lambda _: issues.append('page-error'))
    def on_console(message):
        # Vue 注册失败时会把组件渲染成空标签，页面仍可能没有任何溢出。
        if message.type == 'warning' and message.text.startswith('[Vue warn]: Failed to resolve component:'):
            entry['unresolvedComponents'] = entry.get('unresolvedComponents', 0) + 1
            issues.append('unresolved-component')
    page.on('console', on_console)
    def failed(request,status=None):
        if request.resource_type in ('script','stylesheet','font'):
            issues.append('resource-error')
            entry.setdefault('failedResources',[]).append({
                'type':request.resource_type,'status':status,'local':urlsplit(request.url).netloc==urlsplit(url).netloc,
                'failure': None if status else (request.failure if re.fullmatch(r'net::ERR_[A-Z_0-9]+', request.failure or '') else 'network')})
    page.on('requestfailed', failed)
    page.on('response', lambda r: failed(r.request,r.status) if r.status >= 400 else None)
    try:
        response = page.goto(url, wait_until='load')
        if response and response.status >= 400:
            issues.append('http-error')
        page.locator(args.ready).first.wait_for(state='visible')
        page.wait_for_function("document.fonts.status === 'loaded'")
        if args.resize_check:
            entry['anchor'] = anchor_box(page, args.resize_check)
        if args.focus:
            target=page.locator(args.focus)
            target.first.wait_for(state='visible')
            entry['focusTop']=target.first.evaluate("""e=>{
                e.scrollIntoView({block:'center',behavior:'instant'});
                return Math.round(e.getBoundingClientRect().top);
            }""")
            entry['focusOverflow']=target.evaluate_all('els=>els.slice(0,30).map(e=>Math.max(0,e.scrollWidth-e.clientWidth))')
        # 等待浏览器完成布局，再一次性采集可见控件与局部滚动区。
        entry.update(page.evaluate("""async () => {
            await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
            const root=document.documentElement;
            const rect=e=>e.getBoundingClientRect();
            const controls=[...document.querySelectorAll('button,a[href],input,textarea,select,[role="button"]')]
              .filter(e=>rect(e).width && rect(e).height && getComputedStyle(e).visibility!=='hidden');
            const sizes=controls.map(e=>[Math.round(rect(e).width), Math.round(rect(e).height)]);
            const title=document.querySelector('h1');
            const fontSizes=selector=>[...new Set([...document.querySelectorAll(selector)]
              .filter(e=>rect(e).width && rect(e).height && getComputedStyle(e).visibility==='visible')
              .map(e=>Math.round(parseFloat(getComputedStyle(e).fontSize)*100)/100))].slice(0,12);
            const ctx=document.createElement('canvas').getContext('2d');
            const risk=controls.filter(e=>{
                if(!ctx || e.tagName!=='INPUT' || !e.placeholder || e.value)return false;
                const style=getComputedStyle(e);
                const hint=getComputedStyle(e,'::placeholder');
                ctx.font=hint.font || style.font;
                const available=e.clientWidth-parseFloat(style.paddingLeft)-parseFloat(style.paddingRight);
                return ctx.measureText(e.placeholder).width>available+1;
            }).length;
            return {
              typography:{navigation:fontSizes('nav a, nav button, [role=navigation] a'),headings:fontSizes('h1'),buttons:fontSizes('button')},
              placeholderRisk:risk,
              documentHeight:root.scrollHeight,
              clientWidth:root.clientWidth, overflow:Math.max(0,root.scrollWidth-root.clientWidth),
              rootFont:getComputedStyle(root).fontSize, titleSize:title && getComputedStyle(title).fontSize,
              undefinedControls:[...document.querySelectorAll(
                'b-form-input,b-navbar-toggle,b-button,el-button,el-input,van-button,van-field'
              )].filter(e=>!e.matches(':defined') && rect(e).height &&
                getComputedStyle(e).visibility==='visible' &&
                !e.querySelector('button,input,textarea,a[href],[role=button]')).length,
              controlCount:sizes.length, controlBoxes:sizes.slice(0,100),
              localScrollAreas:[...document.querySelectorAll('body *')].filter(e=>
                e.clientWidth && e.scrollWidth>e.clientWidth+1 && /auto|scroll/.test(getComputedStyle(e).overflowX)).length,
              brokenImages:[...document.images].filter(i=>i.complete && !i.naturalWidth && (i.currentSrc||i.getAttribute('src'))).length
            };
        }"""))
        if getattr(args,'login_entry',None):
            current=urlsplit(page.url)
            if (current.scheme,current.netloc)!=(urlsplit(url).scheme,urlsplit(url).netloc):
                issues.append('page-error')
            elif current.path=='/login' or (current.path=='/' and current.fragment.partition('?')[0]=='/login'):
                entry['loginRoute']='/login' if current.path=='/login' else '/#/login'
        if entry['undefinedControls'] and not entry['controlCount']:
            issues.append('unresolved-component')
        if entry['overflow']:
            issues.append('document-overflow')
        if entry['brokenImages']:
            issues.append('broken-image')
        measure_groups(page, args, entry)
        name = f'{width}x{height}.png'
        page.screenshot(path=args.output/name, full_page=not args.viewport_only,
                        animations='disabled', timeout=args.timeout)
        entry.update(screenshot=name, sha256=digest(args.output/name))
    except TimeoutError:
        issues.append('timeout')
    except Error:
        issues.append('browser-error')
    finally:
        page.close()
    entry['issues'] = sorted(set(issues))
    return entry


def interrupted_scripts(view):
    # 同一服务内只对首屏本地脚本的导航中止补验一次，不能覆盖 HTTP 失败或运行异常。
    failures = view.get("failedResources", [])
    return (view["issues"] == ["resource-error"] and bool(failures)
            and all(f == dict(local=True, type="script", status=None, failure="net::ERR_ABORTED")
                    for f in failures))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('target', help='本地 HTML 路径或预览 URL')
    parser.add_argument('output', type=Path, help='新的截图目录')
    parser.add_argument('--align-left', action='append', nargs=2, metavar=('FIRST','SECOND'),
                        help='对比两个唯一可见元素的左缘，可重复传入 CSS 选择器对')
    parser.add_argument('--gutter',nargs=2,metavar=('SELECTOR','PX'),help='核对指定容器的最小左右留白')
    parser.add_argument('--focus',help='滚动到指定区域，核对局部溢出')
    parser.add_argument('--items', help='要核对的一组并列元素的 CSS 选择器，输出数量和各行分布')
    parser.add_argument('--resize-check', help='连续按 sizes 顺序缩放，对比同一可见元素的边界框和独立加载结果')
    parser.add_argument('--ready', required=True, help='代表内容已就绪的 CSS 选择器')
    parser.add_argument('--sizes', type=sizes, default='390x884,768x1024,1280x1024')
    parser.add_argument('--viewport-only', action='store_true', help='仅截可视区，适合浮层')
    parser.add_argument('--timeout', type=int, default=12000)
    parser.add_argument('--channel', choices=['chrome','msedge','chromium'], default='chrome')
    parser.add_argument('--app', type=Path, help='生成本地交接材料的 Web 应用根目录')
    parser.add_argument('--login-entry', help='首页实际重定向到登录页时使用的本地 Vue 入口')
    parser.add_argument('--entry', help='相对应用根的页面入口')
    parser.add_argument('--skills-root', action='append', type=Path, help='已授权的专项技能目录，可重复')
    args = parser.parse_args()
    if args.gutter and (not args.gutter[1].isdecimal() or not 0<=int(args.gutter[1])<=999):
        parser.error('请提供有效的留白像素值')
    handoff=(args.app,args.entry,args.skills_root)
    if any(handoff) and not all(handoff):
        parser.error('本地交接需同时提供 --app、--entry 和 --skills-root')
    if args.resize_check is not None and (not args.resize_check.strip() or len(args.sizes)<2):
        parser.error('连续缩放需要一个有效锚点和至少两个不同尺寸')
    url = urlsplit(args.target)
    if url.scheme in ('http','https'):
        if not url.hostname or url.username or url.password:
            parser.error('使用不含凭据的预览地址')
        target = args.target
    else:
        source = Path(args.target).resolve()
        if not source.is_file() or source.suffix.lower() not in ('.htm','.html'):
            parser.error('目标 HTML 不可用')
        target = source.as_uri()
    if args.items is not None and not args.items.strip():
        parser.error("请提供非空的元素选择器")
    if args.timeout <= 0 or not args.ready.strip():
        parser.error('请提供就绪选择器和正数超时')
    if args.output.exists():
        parser.error('请指定尚不存在的输出目录，避免覆盖已有结果')
    try:
        from playwright.sync_api import sync_playwright, Error
    except ImportError:
        sys.exit('未验证。请使用已有 Python Playwright 环境或项目自带测试。')
    data = {'review':'pending','channel':args.channel,'views':[],
            'requested':{'views':args.sizes,'resize':args.sizes[1:] if args.resize_check else []}}
    stack=None
    if args.app:
        from detect_frontend_stack import inspect as detect
        stack=detect(argparse.Namespace(root=args.app, entry=args.entry, target='web',
                                        skills_root=args.skills_root, read_guides=True))
    args.output.mkdir(mode=0o700, parents=True, exist_ok=False)
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(channel=args.channel)
            data['browser'] = browser.version
            for width, height in args.sizes:
                result = inspect(browser, target, width, height, args)
                if (not data["views"] and args.app and url.hostname=="127.0.0.1"
                        and interrupted_scripts(result)):
                    cold=args.output/"initial"
                    cold.mkdir(mode=0o700)
                    name=result["screenshot"]
                    (args.output/name).rename(cold/name)
                    data["initial"]=result
                    print(width,height,"本地脚本请求中止，保留 initial 原图，在同一预览重新加载一次")
                    result=inspect(browser,target,width,height,args)
                    result["initialIssues"]=data["initial"]["issues"]
                data['views'].append(result)
                print(width, height, result['issues'] or 'measured')
            if args.resize_check:
                data['resize'] = check_resize(browser, target, data['views'], args)
            browser.close()
    except Error:
        data['error'] = 'browser-unavailable'
        print('未完成。请核实浏览器通道与可用环境。', file=sys.stderr)
    finally:
        if stack is not None:
            if args.login_entry and data['views'] and all(v.get('loginRoute') for v in data['views']):
                stack=detect(argparse.Namespace(root=args.app, entry=args.login_entry, target='web',
                                              skills_root=args.skills_root, read_guides=True))
            path=args.output/'stack.json'
            path.write_text(json.dumps(stack,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
            data['stack_sha256']=digest(path)
        (args.output/'report.json').write_text(json.dumps(data, indent=2)+'\n', encoding='utf-8')
    if stack is not None:
        try:
            shots=verify(args.output)
        except (OSError, ValueError, KeyError):
            sys.exit('本轮截图或专项材料不完整，不能交接。检查 report.json。')
        (args.output/'shots.json').write_text(json.dumps(shots, indent=2)+'\n',encoding='utf-8')
    return int('error' in data or len(data['views'])!=len(args.sizes) or any(v['issues'] for v in data['views'] + data.get('resize', [])))


if __name__ == '__main__':
    sys.exit(main())
