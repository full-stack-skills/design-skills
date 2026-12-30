# 差旅报销审批

审核人对照 3 项费用与合计 880.50 元，决定通过或退回。只演示状态变化，不触发付款。

- [Vue 3.5.22 与 Ant Design Vue 4.2.6](../modern/package.json) · [源码](../modern/ant-vue.js) · [样式](../modern/finance.css)
- 通过 AConfigProvider 的 theme.token 配置 #563baa、44px 控件、8px 圆角和 16px 字号。正文金额用等宽数字。800px 起明细与合计并排，窄屏依次阅读，动作按可用宽度换行。
- 先验证通过分支并重置。选择退回补充，待焦点进入后按 Escape 返回。再打开，空提交应显示错误。输入“补充行程单”，缩窗、确认，检查原因随结果保留。

[打开页面](../preview/ant-vue/index.html) · [框架指南](../../../references/frameworks/ant-vue.md)
