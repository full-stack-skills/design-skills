"""在已构建的副本中运行，截图写入独立输出目录。"""
import functools
import http.server
import io
import sys
import threading
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright, expect

CASES = dict(layui='.layui-btn', tenant='.ant-radio-group', portal='input.form-control',
             merchant='.avue-crud .el-table', sku='.avue-form', iot='canvas', sales='canvas',
             uni='.u-button', lime='canvas', x='.van-tag', electron='[data-run]',
             upgrade='[data-run]', tauri='[data-run]')
CHARTS = {'iot', 'sales', 'uni', 'lime'}
SIZES = [(390,884), (768,1024), (1280,1024), (320,884), (519,884), (521,884), (819,1024), (820,1024)]


def plot(p):
    canvas=p.locator('canvas:visible').first
    expect(canvas).to_be_visible()
    shot=canvas.screenshot()
    img=Image.open(io.BytesIO(shot)).convert('RGB')
    assert img.width>140 and img.height>120 and sum(max(c)-min(c)>45 for c in (img.get_flattened_data() if hasattr(img,'get_flattened_data') else img.getdata()))>100, '图表颜色或面积异常'
    return shot


def exercise(p,name,save):
    def click(label):
        p.get_by_text(label,exact=True).first.click()
    def check(text):
        expect(p.locator('#feedback')).to_contain_text(text)
    def fill(css,text):
        p.locator(css).first.fill(text)
    if name in CHARTS:
        before=plot(p)
    if name=='layui':
        toggle=p.locator('.layui-form-switch,.layui-switch').first
        toggle.click()
        click('保存权限')
        check('必须拥有')
        save('error')
        toggle.click()
        click('仓库专员')
        click('保存权限')
        check('仓库专员已保存 1')
    elif name=='tenant':
        click('南区')
        click('完成复核')
        check('南区已处理')
        save('empty')
        click('北区')
        check('北区待复核')
    elif name=='portal':
        fill('#org','')
        click('保存设置')
        check('不能为空')
        save('error')
        fill('#org','青山集团')
        click('通知偏好')
        click('接收经营周报')
        click('保存设置')
        check('青山集团 已保存')
        expect(p.locator('body')).to_contain_text('周报关闭')
    elif name=='merchant':
        fill('.query input','森禾')
        expect(p.locator('.el-table__row')).to_have_count(2)
        fill('.query input','无匹配')
        check('没有匹配')
        save('empty')
        click('重置')
        expect(p.locator('.el-table__row')).to_have_count(3)
    elif name=='sku':
        click('组合装')
        click('核算库存')
        check('至少 2')
        save('error')
        fill('.el-input-number input','6')
        p.keyboard.press('Tab')
        click('核算库存')
        check('48 件')
    elif name=='iot':
        click('B 区')
        click('暂停同步')
        check('保留上次数据')
        save('error')
        click('重新连接')
        check('同步正常 · B')
        expect(p.locator('.number')).to_contain_text('18')
    elif name=='sales':
        click('线上')
        check('357 件')
    elif name=='uni':
        click('切换西店')
        check('62 单')
        expect(p.locator('.num')).to_contain_text('284')
    elif name=='lime':
        click('切换设备')
        check('24 kWh')
        expect(p.locator('.num')).to_contain_text('112')
    elif name=='x':
        expect(p.locator('.u-btn').first).to_be_visible()
        click('接收工单')
        click('提交结果')
        check('请填写')
        save('error')
        fill('textarea','减振垫已复位')
        click('提交结果')
        check('已完成 · 减振垫已复位')
    elif name=='upgrade':
        click('模拟下载')
        check('模拟网络中断')
        save('error')
        click('重试')
        check('模拟下载完成')
    elif name in ('electron','tauri'):
        boxes=p.locator('input')
        for i in (0,1):
            boxes.nth(i).uncheck()
        run=p.locator('[data-run]')
        run.click()
        check('请至少选择')
        save('error')
        boxes.first.check()
        run.click()
        check('1 份')
        run.click()
        check('已选 1')
    else:
        raise ValueError(name)
    p.wait_for_timeout(350)
    if name in CHARTS:
        assert before!=plot(p), '切换后画面未变化'
    save('after')


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args):
        pass


def verify(browser,base,name,out):
    errors=[]
    p=browser.new_page()
    p.set_default_timeout(4000)
    p.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base) else r.abort())
    p.on('requestfailed',lambda r:errors.append('资源加载失败 '+r.url[:100]))
    p.on('pageerror',lambda e:errors.append(str(e)[:170]))
    def save(state):
        assert p.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), '整页横向溢出'
        if name not in ('uni','lime','x'):
            style=p.locator('#feedback').evaluate("""el=>{
              const s=getComputedStyle(el),grid=document.querySelector('.layout')
              return [s.backgroundColor,s.borderRadius,grid?getComputedStyle(grid).gridTemplateColumns.split(' ').length:0,
                s.getPropertyValue('--el-color-primary').trim()]
            }""")
            assert style[0]==('rgb(255, 240, 230)' if state=='error' or (name=='merchant' and state=='empty') else 'rgb(228, 243, 239)'), style
            assert style[1]=='8px', style
            assert style[2]==(0 if name=='merchant' else 2 if width>=820 else 1), style
            if name in ('merchant','sku'):
                assert style[3]=='#205a97',style
        if name in CHARTS:
            diff=p.locator('canvas:visible').first.evaluate('c=>Math.abs(c.offsetWidth-c.closest("#plot,.plot").clientWidth)')
            assert diff<=2, f'{width} 图表与容器相差 {diff}px'
        p.screenshot(path=out/f'{name}-{width}-{state}.png', full_page=True)
    try:
        for width,height in SIZES:
            p.set_viewport_size({'width':width,'height':height})
            if width in (390,768,1280,320):
                p.goto(base+name+'/')
                expect(p.locator(CASES[name]).first).to_be_visible()
                expect(p.locator('#feedback')).to_be_visible()
                p.wait_for_timeout(450)
                save('initial')
                exercise(p,name,save)
            else:
                p.wait_for_timeout(430)
                save('resize')
            assert not errors,errors
    except Exception:
        p.screenshot(path=out/f'{name}-{width}-failure.png',full_page=True)
        raise
    finally:
        p.close()


if __name__=='__main__':
    out=Path(sys.argv[1]).resolve()
    out.mkdir(parents=True,exist_ok=True)
    root=Path(__file__).resolve().parent/'previews'
    failures=[]
    with http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root))) as server, sync_playwright() as w:
        threading.Thread(target=server.serve_forever,daemon=True).start()
        b=w.chromium.launch(channel='chrome')
        for case in sys.argv[2:] or CASES:
            try:
                verify(b,f'http://127.0.0.1:{server.server_port}/',case,out)
                print('PASS',case,flush=True)
            except Exception as exc:
                print('FAIL',case,str(exc)[:380],flush=True)
                failures.append(case)
        b.close()
        server.shutdown()
    if failures:
        sys.exit(str(failures))
