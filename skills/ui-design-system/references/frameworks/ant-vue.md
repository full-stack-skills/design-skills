# Ant Design Vue

确认实际依赖是 ant-design-vue。这里示例为 Vue 3 和 4.x 组件库。历史主版本需核实 v-model 属性、主题机制与弹层 API，不照搬 React 的 hooks 或其他版本断点。

## 布局与交互

- 明细、对比数字、审批动作分别分组。使用 a-row/a-col 时检查 24 栏跨度、负边距、嵌套沟槽和折叠侧栏。局部双栏按可读宽度切换，保持金额两位小数与数值列末端对齐。
- 用 a-config-provider 的 theme.token 指定 colorPrimary、controlHeight、borderRadius 等项目角色，单组件需求优先局部配置。核实页面与弹窗各自的 CSS 注入和主题上下文。独立静态调用须单独核对。
- 本例用 a-modal 的 v-model:open、a-textarea 的 v-model:value。被退回的业务对象、金额及必填说明在弹窗或上下文中可见。显式区分取消、退回、通过。焦点进入后再测 Escape，关闭后核对回到原按钮，提交后原按钮消失则提供可读结果。
- 审批提交涉及服务时，等待成功再更新状态，防止连点，失败保留原因。演示只在内存更新。

## 复验

比较主页面与弹层按钮计算样式。按键关闭与重新打开、空白校验、保留意见缩窗、退回原因显示、重置和通过分支分别验证。

[4.2.6 主题](https://github.com/vueComponent/ant-design-vue/blob/4.2.6/site/src/vueDocs/customize-theme.zh-CN.md) · [Modal](https://github.com/vueComponent/ant-design-vue/blob/4.2.6/components/modal/index.zh-CN.md) · [审批案例](../../examples/vue/design/ant-vue.md)
