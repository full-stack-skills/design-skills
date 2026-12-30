# 业务示例 11–23

在独立副本运行，避免把依赖和产物带进技能。只用本地样例数据。参阅[页面设计与异常](../../references/page-patterns.md)和[框架约束](../../references/stack-matrix.md)。

| 编号 / 构建名 | 源码与业务任务 | 关键结果 |
|---|---|---|
| 11 layui | [角色权限](web/layui.js) | 拦截缺失的查看权限，切换后仓库专员有 1 项 |
| 12 tenant | [多租户待办](web/tenant.jsx) | 南区复核后为空，北区仍有 1 项 |
| 13 portal | [企业设置](web/portal.js) | 空名称报错，跨分区保存名称及周报偏好 |
| 14 merchant | [签约商户](web/merchant.js) | 森禾 2 行，无匹配，重置 3 行 |
| 15 sku | [商品规格](web/sku.js) | 缺每箱件数不可核算，8 箱 × 6 件得到 48 件 |
| 16 iot | [机房监测](web/iot.js) | B 区 18 °C，断线再恢复 |
| 17 sales | [销售渠道](web/sales.jsx) | 450 → 357 件，柱图与明细联动 |
| 18 uni | [门店订单](uni/pages/home/index.vue) | 东店 470 单，西店 284 单，峰值 62 单 |
| 19 lime | [设备用电](lime/pages/home/index.vue) | A 机组 137 → B 机组 112 kWh，峰值 24 kWh |
| 20 x | [现场检修](x/pages/home/index.uvue) | Web 标签与按钮实装，空记录被拦截，填写后完成 |
| 21 electron | [资料归档](host/main.cjs) | 未选择时提示，归档所选后可撤销 |
| 22 upgrade | [升级提示](host/preload.cjs) | Electron Egg + UpgradeLink SDK 本地模型，中断后重试 |
| 23 tauri | [处理清单](tauri/src/main.rs) | WKWebView 点击生成，检查清单为 2 份 |

## 构建

以下命令在 stacks 的新副本根执行。使用现有 Node、npm、Python 3、Playwright、Pillow 和 Chrome。示例锁定直接包和 npm 解析结果，验证环境为 macOS、Node 24。依赖需事先可用或已获安装授权。每个包独立安装。Vite 脚本可指定一个或多个构建名，默认构建七个 Web 和三个[桌面渲染页](web/desktop.js)。

```sh
(cd web && npm ci --ignore-scripts && node build.mjs)
python3 verify.py ./web-check layui tenant portal merchant sku iot sales electron upgrade tauri
```

跨端使用 macOS HBuilderX 5.39 内置 Vue 2 CLI、Vue 3 / uni-app x Vite 编译器与 Node 18。按需设置 HX_PLUGINS 为实际插件目录。先在副本 lime/uni_modules/lime-echart 准备合法可用的 [lime-echart 2.0.7](https://ext.dcloud.net.cn/plugin?id=4899)，不打包第三方源码。各端独立构建，不覆盖已有目录。x 是 VDOM Web，uview-pro 通过 easycom 注册，Vant 仅用于 Web 的分类标签。

```sh
for mode in uni lime x; do
  (cd "$mode" && npm ci --ignore-scripts) && bash build-uni.sh "$mode" || exit 1
done
python3 verify.py ./all-check
```

[验收程序](verify.py)只在本机回环地址提供 previews。禁用 Python -O。按 390×884、768×1024、1280×1024、320×884 操作，带状态测 519、521、819、820px。检查组件、页面异常、资源、整页宽度和画布实际宽度，比较图表切换前后截图。复看 initial、error、empty、after、resize，出现 failure 时修源码并在新目录复验。只打开预览可运行 `python3 -m http.server 8060 --bind 127.0.0.1 --directory previews`，进入相应构建目录。

## 实际桌面宿主

先完成 Web 构建。Electron 安装需要其运行时。Tauri 需要 Rust、macOS 开发工具和 WebKit。仅验收模式自动操作、抓图并退出，常规模式手动交互。使用全新的绝对输出目录。

```sh
dest="$(mktemp -d)"
mkdir "$dest/plain" "$dest/egg"
(cd host && npm ci && DEMO_PROFILE="$dest/plain" SNAPSHOT="$dest/electron.png" ./node_modules/.bin/electron . && DEMO_PROFILE="$dest/egg" SNAPSHOT="$dest/egg.png" ./node_modules/.bin/electron . --egg)
(cd tauri && SNAPSHOT="$dest/tauri.png" cargo run --locked --features verify)
```

Electron 的 capturePage 与 Tauri 的 [WKWebView 快照](tauri/verify.m)是实际内容区，无系统装饰。未连接生产服务、修改业务文件、安装升级包或验证其他平台。Web 截图只用于渲染层回归。

技术栈识别器的独立测试在原技能根运行 `python3 examples/stacks/test_detection.py`，只用 Python 标准库。示例依赖仅用于演示，不应安装到用户业务项目。
