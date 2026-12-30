# 盘点复核

仓管员在同一屏比较货位、账面数量与实盘，不允许在差异原因缺失时记录异常。演示数据重置后恢复 48 件。

- [Vue 2.7.16 与 Element UI 2.15.14](../legacy/package.json) · [源码](../legacy/element-ui.js) · [样式](../legacy/stock.css)
- 使用 theme-chalk 的 Button、InputNumber 和 Input。主色 #285598 仅作用于本页，面板圆角 8px，数量控件高度 44px。标签在上，账面和实盘值都注明件数。
- 760px 起左侧商品、右侧录入，低于此值先读商品。减 1 件后提交，显示差异必填。输入原因，缩窗后复查文本，再提交核对“实盘 47 件，少 1 件”。成功后禁止改数。重置可重新操作。

[打开页面](../preview/element-ui/index.html) · [框架指南](../../../references/frameworks/element-ui.md)
