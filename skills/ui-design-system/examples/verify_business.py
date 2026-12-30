"""用 Python Playwright 和本机 Chrome 离线复验五个流程。输出必须是新目录。"""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

BASE = Path(__file__).resolve().parent
SIZES = [(390, 884), (768, 1024), (1280, 1024)]
CASES = {
    'mobile-app': [720],
    'enterprise-admin': [768, 992],
    'dashboard': [720],
    'collaboration-tool': [880],
    'content-website': [840],
}


def measure(page):
    return page.evaluate("""() => {
      const bad = [...document.querySelectorAll('main,section,article,h1,h2,p,button,nav,header,dialog[open]')]
        .filter(e => e.clientWidth && e.scrollWidth-e.clientWidth>2 && getComputedStyle(e).overflowX==='visible');
      return {width:innerWidth, root:getComputedStyle(document.documentElement).fontSize,
        overflow: document.documentElement.scrollWidth - innerWidth,
        wide: bad.map(e => e.tagName+'.'+e.className), title:document.title};
    }""")


def verify(page, name, width, out):
    button = lambda label: page.get_by_role('button', name=label, exact=True)
    def snap(state):
        current = page.viewport_size['width']
        page.screenshot(path=out / f'{name}-{current}-{state}.png', full_page=False, animations='disabled')
    def resize():
        page.set_viewport_size({'width': 390 if width != 390 else 1280, 'height': 884})
        page.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
        result = measure(page)
        assert not result['overflow'] and not result['wide'], (name, result)
    status = page.locator('#feedback')
    if name == 'mobile-app':
        assert page.locator('.adm-button').count()
        expect(button('11:00 已满')).to_be_disabled()
        button('周日 18').click()
        button('14:00').click()
        resize()
        expect(button('14:00')).to_have_attribute('aria-pressed', 'true')
        button('确认预约').click()
        expect(status).to_contain_text('刚被约满')
        expect(button('确认预约')).to_be_disabled()
        if width == 1280:
            page.locator('#feedback').scroll_into_view_if_needed()
            snap('conflict')
        button('15:30').click()
        button('确认预约').click()
        expect(status).to_contain_text('15:30')
        button('取消预约').click()
        expect(status).to_contain_text('已取消')
    elif name == 'enterprise-admin':
        assert page.locator('.ant-btn').count() and page.locator('.ant-row').count()
        query = page.locator('#query')
        query.fill('不存在的订单' * 20)
        expect(status).to_contain_text('没有匹配')
        button('重置').click()
        query.fill('8041')
        page.get_by_label('选择 8041').check()
        resize()
        expect(query).to_have_value('8041')
        button('批量出库').click()
        expect(page.locator('dialog[open]')).to_contain_text('8041')
        if width == 1280:
            snap('confirm')
        button('返回修改').click()
        expect(page.get_by_label('选择 8041')).to_be_checked()
        button('批量出库').click()
        button('确认出库').click()
        expect(status).to_contain_text('已出库')
        expect(button('批量出库')).to_be_disabled()
    elif name == 'dashboard':
        assert page.locator('[data-v-app]').count()
        expect(page.locator('#total')).to_have_text('1058')
        button('西区').click()
        expect(page.locator('#total')).to_have_text('918')
        button('周三').click()
        prior = page.locator('#detail').inner_text()
        resize()
        expect(page.locator('#detail')).to_have_text(prior)
        expect(page.locator('#detail')).to_contain_text('周三')
        button('暂停同步').click()
        expect(status).to_contain_text('上次')
        expect(page.locator('#detail')).to_contain_text('96 单')
        if width == 1280:
            snap('offline')
        button('重新连接').click()
        expect(status).to_contain_text('已同步')
    elif name == 'collaboration-tool':
        button('编辑 交付清单').click()
        note = page.locator('#note')
        note.fill('核对发货批次')
        resize()
        expect(note).to_have_value('核对发货批次')
        page.locator('#stage').select_option('2')
        if width == 1280:
            snap('editing')
        button('保存变更').click()
        expect(page.locator('#lane2')).to_contain_text('交付清单')
        button('撤销移动').click()
        expect(page.locator('#lane0')).to_contain_text('交付清单')
        button('编辑 交付清单').click()
        page.keyboard.press('Escape')
        expect(button('编辑 交付清单')).to_be_focused()
    else:
        query = page.get_by_role('searchbox')
        query.fill('不存在的章节')
        expect(status).to_contain_text('无匹配')
        button('清除').click()
        query.fill('曝光')
        page.get_by_role('link',name='02 曝光补偿').click()
        resize()
        assert page.url.endswith('#exposure')
        expect(query).to_have_value('曝光')
        button('大字阅读').click()
        expect(button('标准字号')).to_be_visible()
        if width == 1280:
            snap('large')
        assert page.locator('#exposure').evaluate('e=>e.getBoundingClientRect().top < innerHeight')
    result = measure(page)
    assert not result['overflow'] and not result['wide'], (name, result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path)
    parser.add_argument('--case', choices=CASES)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='chrome')
        print('Chrome',browser.version)
        for name in ([args.case] if args.case else CASES):
            doc = BASE / name / 'index.html'
            assert doc.is_file(), doc
            errors = []
            page = browser.new_page(offline=True)
            page.set_default_timeout(3000)
            page.on('pageerror',lambda e: errors.append(str(e)))
            page.on('requestfailed',lambda r: errors.append(r.url))
            for w, h in SIZES:
                page.set_viewport_size({'width': w, 'height': h})
                page.goto(doc.as_uri())
                page.locator('main h1').wait_for()
                page.evaluate('document.fonts.ready')
                page.mouse.move(0, 0)
                page.screenshot(path=args.out / f'{name}-{w}.png', full_page=True, animations='disabled')
                result = measure(page)
                assert not result['overflow'] and not result['wide'], (name, result)
                page.keyboard.press('Tab')
                assert page.evaluate('document.activeElement !== document.body')
                verify(page,name,w,args.out)
            page.goto(doc.as_uri())
            page.locator('main h1').wait_for()
            if name == 'enterprise-admin':
                page.get_by_label('选择 8041').check()
                expect(page.get_by_role('button',name='批量出库')).to_have_css('background-color','rgb(33, 89, 198)')
                page.get_by_label('选择 8043').check()
                page.get_by_role('button',name='批量出库').click()
                expect(page.locator('dialog')).to_contain_text('8041、8043')
                page.get_by_role('button',name='确认出库').click()
                expect(page.locator('#feedback')).to_contain_text('8041、8043 已出库')
                page.set_viewport_size({'width':1280,'height':1024})
                # 固定视口，只改变工作区，模拟侧面板。验证容器查询独立生效。
                expect(page.locator('tbody tr').first).to_have_css('display','table-row')
                page.locator('.surface').evaluate("e=>e.style.width='610px'")
                expect(page.locator('tbody tr').first).to_have_css('display','grid')
                page.locator('.surface').evaluate("e=>e.style.removeProperty('width')")
            if name == 'mobile-app':
                page.get_by_role('button',name='09:30').click()
                expect(page.locator('.adm-button')).to_have_css('background-color','rgb(150, 68, 37)')
            cdp = page.context.new_cdp_session(page)
            for font in [16,32]:
                cdp.send('Page.setFontSizes', {'fontSizes':{'standard':font}})
                for w in [320,390,768,1280]+[w for x in CASES[name] for w in (x-1,x)]:
                    page.set_viewport_size({'width':w,'height':884})
                    page.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
                    result = measure(page)
                    if name in ['enterprise-admin','mobile-app']:
                        action = page.locator('.ant-btn-primary' if name == 'enterprise-admin' else '.adm-button').first
                        expect(action).to_have_css('font-size', f'{font}px', timeout=800)
                    if name == 'enterprise-admin':
                        baselines = page.locator('.stat b').evaluate_all('els=>els.map(e=>e.getBoundingClientRect().bottom)')
                        assert max(baselines)-min(baselines)<1, (font, w, 'summary misaligned', baselines)
                    if name == 'enterprise-admin' and w <= 390:
                        assert page.locator('tbody td:nth-child(6)').evaluate_all('''els=>els.every(e=>
                            e.clientHeight <= parseFloat(getComputedStyle(e).lineHeight) + 7
                            && e.scrollWidth <= e.clientWidth + 1)'''), (font, w, 'amount split')
                    if font == 32 and w == 390:
                        page.screenshot(path=args.out / f'{name}-390-font32.png',full_page=True,animations='disabled')
                    assert result['root']==f'{font}px' and not result['overflow'] and not result['wide'], (name,result)
            assert not errors, errors
            page.close()
            print(name,'OK',flush=True)
        browser.close()


if __name__ == '__main__':
    main()
