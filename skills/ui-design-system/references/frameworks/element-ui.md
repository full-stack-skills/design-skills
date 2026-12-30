# Vue 2 与 Element UI

先查 Vue 主版本、element-ui 导入、theme-chalk 入口及是否使用自定义前缀或二次封装。已有应用先保留 Vue 2 的事件、插槽和样式契约。新项目需要另行评估 Vue 2 的[维护状态](https://v2.vuejs.org/eol/)，不因参考示例主动降级。

## 布局与交互

- 栅格采用 24 分配时，核对 el-row 的 gutter 与容器外缘。索引、单号和金额分别决定对齐。窄屏先让表单标签换到字段上方，宽表只在内容区滚动，保留选择和结果总数。
- 密度来自 Vue.use 的 size、表单或组件自身配置。核对默认、medium、small、mini 的真实控件高度和图标热区。窄屏输入数量时让加减键与输入框同高。差异原因等条件字段预留错误位置。
- 数量使用组件 v-model，区分清空、0 和未修改。正式表单按 model、prop 和规则统一校验。对话框按当前库的 visible 和 .sync 契约核对关闭与取消，检查 append-to-body 后主题覆盖。
- 已有 Sass 工程沿用主题编译入口的 $--color-primary 和字体资源路径。使用预编译 CSS 时按项目约定局部覆写交互态，核查实际命中顺序。Element Plus 的 --el-* 变量不能直接控制这里的预编译样式。

## 复验

核对加减按钮、键盘输入、输入清空、零库存、差异必填、失焦后数值、窄屏重排及提交后的不可编辑态。图标缺失时先查 theme-chalk 的字体文件和打包路径。

[主题来源](https://github.com/ElemeFE/element/blob/dev/examples/docs/zh-CN/custom-theme.md) · [计数器](https://github.com/ElemeFE/element/blob/dev/examples/docs/zh-CN/input-number.md) · [盘点案例](../../examples/vue/design/element-ui.md)
