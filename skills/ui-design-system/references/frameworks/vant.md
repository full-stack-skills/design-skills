# Vant 移动 Web

核对 vant 主版本、Vue 主版本和 CSS 引入方式。Vant 4 面向 Vue 3。已有 Vue 2 产品按实际依赖查阅对应版本。检查项目是否已做 rem、viewport 或 PostCSS 转换，避免二次缩放。

## 布局与交互

- 优先单列。商品、履约条件、数量、总额和提交形成连续阅读顺序。宽屏可以并排展示摘要和操作，注意限定可读宽度。使用固定底栏时为正文预留真实高度与安全区，键盘打开后再量遮挡。
- 通过 van-config-provider 的 theme-vars 映射 primaryColor、buttonPrimaryBackground 等键。默认局部变量只作用于其覆盖区域。弹层传送后查实际父节点，仅在确实需要全局主题时使用 global 范围。按需加载组件要同时加载基础和组件样式。
- Stepper 区分最小值、最大值、禁用输入及长按行为。商品数量、单价、库存提示、总额和按钮状态必须同一次更新。库存变少时解释可购买上限，允许调减，保留用户重新确认的机会。
- 确认触控命中区域、增减按钮禁用语义与对比度。字体放大时数量控件可整体换行，不能覆盖单价。使用整数最小货币单位进行需要小数的金额运算。

## 复验

在 390px 用触摸模拟增量与提交，校验库存不足、缩窗、调回 1 份、增加键禁用和金额复算。设备安全区、软键盘、长按连增另测。

[主题](https://github.com/youzan/vant/blob/main/packages/vant/src/config-provider/README.zh-CN.md) · [步进器](https://vant-ui.github.io/vant/#/zh-CN/stepper) · [自提案例](../../examples/vue/design/vant.md)
