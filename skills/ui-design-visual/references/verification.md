# Verification：输出验证流程

一些 design-agent 原生环境（如 Claude.ai Artifacts）有内置的 `fork_verifier_agent` 起 subagent 用 iframe 截图检查。大部分 agent 环境（Claude Code / Codex / Cursor / Trae / 等）里没有这个内置能力——用 Playwright 手动做就能覆盖相同的验证场景。

## 验证清单

每次产出HTML后，按这个清单做一遍：

### 1. 浏览器渲染检查（必做）

最基础：**HTML能不能打开**？在macOS上：

```bash
open -a "Google Chrome" "/path/to/your/design.html"
```

或者用Playwright截图（下一节）。

### 2. 控制台错误检查

HTML文件里最常见的问题是JS报错导致白屏。用Playwright跑一遍：

```bash
python3 /mnt/skills/user/ui-design-visual/scripts/verify.py path/to/design.html
```

这个脚本会：
1. 用headless chromium打开HTML
2. 默认将截图保存到 HTML 所在目录下的 `screenshots/`
3. 抓取控制台错误
4. 报告status

先将示例里的挂载路径换成当前宿主的实际技能目录。只加载已获准、来源可信且使用演示数据的 HTML。浏览器会执行其中的脚本和资源请求。先检查外链与数据范围，禁止用真实用户记录或访问令牌制作截图。诊断只输出问题类型与视口。如需原文，在授权的本机浏览器开发者工具里核查并脱敏。页面脚本异常使检查失败，普通警告仍需另行复核。

详见`scripts/verify.py`。

### 3. 多视口检查

如果是响应式设计，抓多个viewport：

```bash
python3 /mnt/skills/user/ui-design-visual/scripts/verify.py design.html --viewports 1920x1080,1440x900,768x1024,375x667
```

已安装 Chrome 或 Edge 时可分别指定 `--channel chrome` 或 `--channel msedge`。不指定时沿用 Playwright 的 Chromium。缺少运行条件时列出缺项，未经授权不安装。

```bash
python3 /mnt/skills/user/ui-design-visual/scripts/verify.py deck.html --viewports 390x884,768x1024,1280x1024 --slides 2 --channel chrome
```

三种视口、两页应保留六张截图，如 `deck-390x884-slide-01.png`。脚本以 2 倍像素密度截图，390×884 的视口对应 780×1768 的图片。单视口仍输出 `deck-slide-01.png`。核对两页内容确实切换，避免将重复画面当作翻页成功。

### 4. 交互检查

静态截图无法验证开关、动画和按钮切换。在可信的演示页面实际操作并检查结果。若环境支持录屏且已获授权，可在现有 Python Playwright 会话内为新上下文指定录制目录。

```python
context = browser.new_context(record_video_dir="recordings/")
try:
    page = context.new_page()
    page.goto(file_url)
    page.keyboard.press("ArrowRight")
    page.wait_for_timeout(500)
finally:
    context.close()  # 关闭上下文后写完录像
```

### 5. 幻灯片逐页检查

Deck类HTML，一张张截：

```bash
python3 /mnt/skills/user/ui-design-visual/scripts/verify.py deck.html --slides 10  # 截前10张
```

生成 `deck-slide-01.png`、`deck-slide-02.png`... 方便快速浏览。

## Playwright Setup

先核对运行 `verify.py` 的 Python 环境能否导入 Playwright。Node.js 版本无法提供 Python 模块。仅在已获安装授权且依赖缺失时，在项目虚拟环境按需执行。

```bash
python3 -m pip install playwright
# 已指定可用的 Chrome 或 Edge 时可省略浏览器下载
python3 -m playwright install chromium
```

## 截图最佳实践

### 截完整页面

```python
page.screenshot(path='full.png', full_page=True)
```

### 截viewport

```python
page.screenshot(path='viewport.png')  # 默认只截可见区域
```

### 截特定元素

```python
element = page.query_selector('.hero-section')
element.screenshot(path='hero.png')
```

### 高清截图

```python
page = browser.new_page(device_scale_factor=2)  # retina
```

### 等动画结束再截

```python
page.wait_for_timeout(2000)  # 等2秒让动画settle
page.screenshot(...)
```

## 把截图发给用户

### 本地截图直接打开

```bash
open screenshot.png
```

用户会在自己的 Preview/Figma/VSCode/浏览器 里看。

### 协作分享

默认保留本地截图。仅在用户明确授权外发后，核对接收人和访问范围，脱敏后通过指定渠道分享。

## 验证出错时

### 页面白屏

先排查控制台报错、资源加载失败和渲染条件。常见原因如下。

1. React+Babel script tag的integrity hash对不对（见`react-setup.md`）
2. 是不是`const styles = {...}`命名冲突
3. 跨文件的组件有没有export到`window`
4. JSX语法错误（babel.min.js不报错，换babel.js非压缩版）

### 动画卡

- 用Chrome DevTools Performance tab录一段
- 找layout thrashing（频繁的reflow）
- 动效优先用`transform`和`opacity`（GPU加速）

### 字体不对

- 检查`@font-face`的url是否可访问
- 检查fallback字体
- 中文字体加载慢：先显示fallback，加载完再切换

### 布局错位

- 检查`box-sizing: border-box`是否全局应用
- 检查`*  margin: 0; padding: 0`reset
- Chrome DevTools里打开gridlines看实际布局

## 验证=设计师的第二双眼

**永远要自己过一遍**。AI写代码时经常出现：

- 看起来对但interaction有bug
- 静态截图好但scroll时错位
- 宽屏好看但窄屏崩
- Dark mode忘了测
- Tweaks切换后某些组件没响应

**最后1分钟的验证可以省1小时的返工**。

## 常用验证脚本命令

```bash
# 基础：打开+截图+抓错
python3 /mnt/skills/user/ui-design-visual/scripts/verify.py design.html

# 多viewport
python3 /mnt/skills/user/ui-design-visual/scripts/verify.py design.html --viewports 1920x1080,375x667

# 多slide
python3 /mnt/skills/user/ui-design-visual/scripts/verify.py deck.html --slides 10

# 输出到指定目录
python3 /mnt/skills/user/ui-design-visual/scripts/verify.py design.html --output ./screenshots/

# headless=false，打开真实浏览器给你看
python3 /mnt/skills/user/ui-design-visual/scripts/verify.py design.html --show
```
