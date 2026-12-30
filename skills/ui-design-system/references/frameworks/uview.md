# uni-app 与 uView

先确认项目是 uni-app 还是 uni-app x，再查 manifest.json 的 Vue 版本、目标平台、pages.json、分包、easycom、uni_modules 或 npm 实际来源。uview-ui、uview-plus 和其他分支需分别对照组件 API。本例用经典 uni-app 的 Vue 2 编译器和 npm 包 uview-ui 2.0.38。

## 布局与交互

- 按现有端的组件模型使用 view、text、u-input 和 u-button。核对 main.js 插件注册、uni.scss 主题导入、App.vue 全局样式、easycom 映射及编译器的依赖转译。缺失任一项都可能出现有标签却无交互或无样式的情况。
- 分清页面配置、自定义导航、安全区和滚动容器。窄端先看货架、面单，再输入和确认。宽屏可并列展示。H5 能使用的 grid、DOM、CSS 媒体查询不能直接推论为 nvue 或小程序能力。
- 查 manifest 的 transformPx 以及项目 rpx 宽屏配置。保留原项目单位策略。本例显式关闭 px 自动转换，以 rpx 控制部分留白，以 px 表达字号和断点。旧工程修改全局开关前先量其他页面，优先局部修复。
- uView 主题优先查 theme.scss、组件属性及 customStyle。核实 color、fontSize 的实际单位。编译后检查 u-input 内真实输入框与 u-button 命中层。核验码以字符串保存，考虑前导零、输入法、重复核销和服务失败。
- 核对成功与包裹实际交付分两步。本地示例的演示码和状态机不能用于生产校验。

## 复验

H5 从真实编译入口检查 uni-page、Vue.version、uni.$u.config.version、计算字号、窄屏单栏及宽屏双栏。遇到编译成功但 uni 未定义，核对编译器上下文与输入真实路径。小程序另查开发者工具与真机，App 单独查系统导航、软键盘、安全区及返回键。

[安装配置](https://uviewui.com/components/npmSetting) · [页面单位](https://uniapp.dcloud.net.cn/tutorial/syntax-css.html) · [manifest](https://uniapp.dcloud.net.cn/collocation/manifest.html) · [核销案例](../../examples/vue/design/uview.md)
