# Vue 与 uni-app 的设计决策

先从路由定位组件包、版本和实际 Provider。只读本次命中的一行。版本号、主色与断点来自可运行案例，其他项目沿用自身配置。Vue 2 和 Vue 3 只是运行框架，组件库才决定主题契约。

| 端与库 | 优先核查 | 交互复验 |
|---|---|---|
| [Vue 2 + Element UI](frameworks/element-ui.md) | 主题编译、字体、size、组件绑定 | [盘点差异](../examples/vue/design/element-ui.md) |
| [Vue 3 + Element Plus](frameworks/element-plus.md) | 命名空间、局部 CSS 变量、不同状态 | [维修派单](../examples/vue/design/element-plus.md) |
| [Ant Design Vue](frameworks/ant-vue.md) | Vue 的 token 和弹层焦点 | [费用审批](../examples/vue/design/ant-vue.md) |
| [Vant](frameworks/vant.md) | theme-vars 作用域、触控、限购 | [商品自提](../examples/vue/design/vant.md) |
| [uni-app + uView](frameworks/uview.md) | 编译端、easycom、单位转换与安全区 | [取件核销](../examples/vue/design/uview.md) |

## 如何使用

[直接打开五个示例](../examples/vue/index.html)。源码按 legacy、modern、uni 三个依赖目录隔离，preview 是可离线打开的成品。设计说明可作为目标项目 DESIGN.md 的局部示例。禁止把测试按钮、演示口令或模拟状态写到生产流程。

在技能根目录使用已有 Python Playwright 和 Chrome 执行验证，输出用新目录。支持 --case element-ui、element-plus、ant-vue、vant 或 uview。复验读取页面绑定的实际版本、组件结构、动作结果、主题计算值和断点。默认三视口，另测 320px、各自断点的前一像素与断点值、1280px。查看所有截图，发现问题修复源码后重建复验。不要用 Python -O。

```sh
python3 examples/vue/verify.py "$NEW_OUTPUT"
```

## 修改示例后重建

在已获授权、具备构建依赖的独立副本中，进入 examples/vue。三份依赖锁分别还原。使用已有 HBuilderX 中的 Vue 2 uniapp-cli 和对应 Node。以下为本次 macOS 环境，其他环境按实际路径替换。示例不包含 HBuilderX，不能用 Vue 3 的 uniapp-cli-vite 替换此编译器。

```sh
set -e
for dir in legacy modern uni; do
  (cd "$dir" && npm ci --ignore-scripts --no-audit --no-fund)
done
plugins=/Applications/HBuilderX.app/Contents/HBuilderX/plugins
NODE_OPTIONS=--openssl-legacy-provider node build.cjs rebuilt "$plugins/uniapp-cli" "$plugins/node18/node"
python3 verify.py "$NEW_OUTPUT" --root rebuilt
```

本次编译器包 uniapp-cli 为 5.39.2026120417.4414。Node 兼容开关仅限该旧版构建命令。构建目录必须全新，成功后核对四个 Web 入口、uview 入口与静态文件、THIRD-PARTY.txt。仅同步这些文件，排除编译器生成的隐藏目录和 node_modules。保留 [图标许可](https://github.com/ant-design/ant-design-icons/blob/master/LICENSE) 和编译包内声明。更换编译器后重新核实运行版本和视觉表现。

H5 使用浏览器断言。要声称 App 或小程序验收通过，需另行编译并在对应运行端操作、截图和记录限制。
