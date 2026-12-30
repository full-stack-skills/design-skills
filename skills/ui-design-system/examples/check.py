"""在已有 Playwright + Chrome 环境运行。参数为一个新的截图目录。"""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright


def check(page, width, height, columns, out):
    page.set_viewport_size({"width": width, "height": height})
    page.mouse.move(0, 0)  # 避免上个视口的悬停态进入基线截图
    page.goto(Path(__file__).with_name("index.html").resolve().as_uri())
    page.evaluate("document.fonts.ready")
    cards = page.locator("article:visible")
    assert cards.count() == 6
    boxes = [card.bounding_box() for card in cards.all()]
    assert sum(box["y"] == boxes[0]["y"] for box in boxes) == columns, width
    assert all(abs(box["x"] - boxes[i % columns]["x"]) < 1 for i, box in enumerate(boxes))
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert page.locator("article a").count() == 6
    links = [link.bounding_box() for link in page.locator("article a").all()]
    for i, link in enumerate(links):
        assert abs(link["y"] - links[i - i % columns]["y"]) < 1, width
    size, line = page.locator("h1").evaluate("""h => {
        const style = getComputedStyle(h)
        return [parseFloat(style.fontSize), parseFloat(style.lineHeight)]
    }""")
    assert 32 <= size <= 40 and abs(line - size - 8) < .1
    assert page.locator("article a").evaluate_all(
        "a => a.every(x => x.protocol === 'https:' && x.getBoundingClientRect().height >= 44)"
    )
    if width in (390, 768, 1280):
        page.screenshot(path=out / f"{width}.png", full_page=True)

    search = page.get_by_role("searchbox")
    page.keyboard.press("Tab")
    assert search.evaluate("s => s === document.activeElement")
    for name, expected in [("移动应用", "Apple HIG"), ("办公协作", "Fluent"), ("企业后台", "Carbon")]:
        button = page.get_by_role("button", name=name)
        button.click()
        assert button.get_attribute("aria-pressed") == "true"
        assert cards.count() == 2 and expected in " ".join(cards.all_inner_texts())
    search.fill("Apple")
    assert cards.count() == 0
    search.fill("  cArbon  ")
    assert cards.count() == 1 and "Carbon" in cards.inner_text()
    search.fill("无此规范" * 30)
    assert cards.count() == 0 and page.get_by_text("没有匹配的规范").is_visible()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    if width == 390:
        page.screenshot(path=out / "empty.png")
    reset = page.get_by_role("button", name="清空搜索")
    reset.focus()
    page.keyboard.press("Enter")
    assert cards.count() == 6 and search.input_value() == ""
    assert search.evaluate("s => s === document.activeElement")
    print(f"{width} × {height} / {columns} columns OK")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    out = parser.parse_args().output
    out.mkdir(parents=True, exist_ok=False)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        print(browser.version)
        page = browser.new_page(offline=True)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        for case in [(390, 884, 1), (768, 1024, 2), (1280, 1024, 3),
                     (320, 640, 1), (639, 900, 1), (640, 900, 2),
                     (1023, 900, 2), (1024, 900, 3)]:
            check(page, *case, out)
        assert not errors, errors
        browser.close()


if __name__ == "__main__":
    main()
