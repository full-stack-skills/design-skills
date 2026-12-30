"""在新目录存放截图。仅访问本地构建，不接入业务服务。"""
import argparse
from pathlib import Path
import json
from playwright.sync_api import sync_playwright, expect

BASE = Path(__file__).resolve().parent
CASES = {
    'element-ui': ('2.7.16','2.15.14','.el-input-number', '.el-button--primary', '#285598', 760),
    'element-plus': ('3.5.22','2.14.10','.el-radio-group', '.el-button--primary', '#006b61', 820),
    'ant-vue': ('3.5.22','4.2.6','.ant-tag', '.ant-btn-primary', '#563baa', 800),
    'vant': ('3.5.22','4.10.2','.van-stepper', '.van-button--primary', '#ae431f', 760),
    'uview': ('2.6.11', '2.0.38','uni-page .u-input', '.u-button', '#086283', 700),
}
SIZES = [(390,884),(768,1024),(1280,1024)]


def layout(page):
    page.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
    errors = page.evaluate("""() => {
      const bad = [...document.querySelectorAll('main,article,section,button,h1,h2,.panel,.ant-modal-content,.van-popup,uni-page-body,.ticket')]
        .filter(e=>e.clientWidth && e.scrollWidth>e.clientWidth+2 && getComputedStyle(e).overflowX!=='auto')
        .map(e=>e.tagName+'.'+e.className)
      if(document.documentElement.scrollWidth>innerWidth)bad.push('document')
      return bad
    }""")
    assert not errors, errors


def run(page,key,w,out):
    def click(t):
        target=page.locator('uni-button').filter(has_text=t) if key=='uview' else page.get_by_text(t,exact=True).last
        if w==390 and key in ('vant','uview'):
            target.tap()
        else:
            target.click()
    status=page.locator('#result')
    def check(t): expect(status).to_contain_text(t)
    def resize():
        page.set_viewport_size({'width':1280 if w==390 else 390,'height':884})
        layout(page)
        page.set_viewport_size({'width':w,'height':884 if w==390 else 1024})
        layout(page)
    def capture(state):
        layout(page)
        page.screenshot(path=out/f'{key}-{w}-{state}.png',animations='disabled',full_page=False)
    def failure():
        status.scroll_into_view_if_needed()
        if w==390: capture('error')
    if key=='element-ui':
        page.locator('.el-input-number__decrease').click()
        click('提交盘点')
        check('填写差异原因')
        failure()
        field=page.locator('textarea')
        field.fill('外包装破损')
        resize()
        expect(field).to_have_value('外包装破损')
        click('提交盘点')
        check('实盘 47 件')
        check('少 1 件')
    elif key=='element-plus':
        expect(page.locator('.el-button--primary')).to_be_disabled()
        click('陈然')
        expect(page.locator('.el-button--primary')).to_be_enabled()
        expect(page.locator('.el-button--primary')).to_have_css('background-color','rgb(0, 107, 97)')
        click('确认派单')
        check('档期冲突')
        failure()
        expect(page.locator('.el-radio input').first).to_be_disabled()
        click('吴青')
        resize()
        click('确认派单')
        check('已派给吴青')
    elif key=='ant-vue':
        click('通过审批')
        check('已通过')
        click('重新演示')
        click('退回补充')
        page.locator('.ant-modal textarea').wait_for()
        expect(page.locator('.ant-modal .ant-btn-primary')).to_have_css('background-color','rgb(86, 59, 170)')
        page.wait_for_function("document.querySelector('.ant-modal-wrap:focus-within') !== null")
        page.keyboard.press('Escape')
        expect(page.locator('.ant-modal')).not_to_be_visible()
        expect(page.get_by_role('button',name='退回补充')).to_be_focused()
        click('退回补充')
        click('确认退回')
        expect(page.locator('.ant-modal')).to_contain_text('请填写退回原因')
        failure_modal=page.locator('.ant-modal .error')
        expect(failure_modal).to_be_visible()
        page.locator('.ant-modal textarea').fill('补充行程单')
        resize()
        expect(page.locator('.ant-modal textarea')).to_have_value('补充行程单')
        page.wait_for_function("document.querySelector('.ant-modal-wrap:focus-within') !== null")
        if w==390: capture('review')
        click('确认退回')
        check('已退回')
        check('补充行程单')
    elif key=='vant':
        plus=page.locator('.van-stepper__plus')
        if w==390:
            plus.tap()
        else:
            plus.click()
        expect(page.locator('#total')).to_contain_text('56')
        click('确认自提')
        check('库存仅剩 1 份')
        failure()
        resize()
        page.locator('.van-stepper__minus').click()
        expect(page.locator('#total')).to_contain_text('28')
        expect(page.locator('.van-stepper__plus')).to_have_attribute('aria-disabled','true')
        check('已调为 1 份')
        click('确认自提')
        check('取餐号 A16')
    else:
        field=page.locator('.u-input input')
        field.fill('1234')
        click('核对取件码')
        check('取件码不匹配')
        failure()
        resize()
        expect(field).to_have_value('1234')
        field.fill('3716')
        click('核对取件码')
        check('核对成功')
        click('确认交付')
        check('已交付')
    status.scroll_into_view_if_needed()
    if w==390: capture('done')
    if key=='uview':
        expect(page.locator('uni-button')).to_contain_text('重新演示')
    else:
        expect(page.locator(CASES[key][3]).first).not_to_be_visible()
    click('重新演示')


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('out',type=Path)
    ap.add_argument('--case',choices=CASES)
    ap.add_argument('--root',type=Path,default=BASE/'preview')
    args=ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    results=[]
    with sync_playwright() as p:
        b=p.chromium.launch(channel='chrome')
        for key in [args.case] if args.case else CASES:
            vue,lib,component,action,color,edge=CASES[key]
            doc=(args.root/key/'index.html').resolve()
            assert doc.is_file(),doc
            page=b.new_page(offline=True,reduced_motion='reduce',has_touch=key in ('vant','uview'))
            page.set_default_timeout(4000)
            errors=[]
            page.on('pageerror',lambda err:errors.append(str(err)))
            page.on('requestfailed',lambda req:errors.append(req.url.split('/')[-1][:90]))
            for w,h in SIZES:
                page.set_viewport_size({'width':w,'height':h})
                page.goto(doc.as_uri())
                page.locator(component).first.wait_for()
                page.evaluate('document.fonts.ready')
                page.mouse.move(0,0)
                version=page.locator('#runtime').get_attribute('data-version')
                assert version==vue+'/'+lib,version
                rgb='rgb('+', '.join(str(int(color[i:i+2],16)) for i in (1,3,5))+')'
                if key=='element-plus':
                    rgb='rgb(82, 125, 120)'  # 初次加载是禁用态，选人后另验启用色。
                expect(page.locator(action).first).to_have_css('background-color',rgb,timeout=1500)
                if key=='uview':
                    expect(page.locator('.title')).to_have_css('font-size','30px',timeout=500)
                    expect(page.locator('.ticket')).to_have_css('display','block' if w<700 else 'grid')
                layout(page)
                page.screenshot(path=args.out/f'{key}-{w}.png',full_page=True,animations='disabled')
                run(page,key,w,args.out)
                expect(page.locator(action).first).to_be_visible()
                assert not errors,errors
                results.append([key,version,w,h])
                print(*results[-1],flush=True)
            for width in [320,edge-1,edge,1280]:
                page.set_viewport_size({'width':width,'height':884})
                layout(page)
                holder=page.locator('.ticket' if key=='uview' else '.columns')
                columns=holder.evaluate('e=>getComputedStyle(e).gridTemplateColumns.split(" ").length')
                assert columns==(2 if width>=edge else 1), (key,width,columns)
            assert not errors,errors
            page.close()
        (args.out/'results.json').write_text(json.dumps({'chrome':b.version,'runs':results},indent=2))
        b.close()

if __name__=='__main__':
    main()
