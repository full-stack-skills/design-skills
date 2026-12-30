# 面包门店自提

顾客核对商品、过敏原、取货时段与门店后调节份数。库存冲突时允许主动减少数量并重新确认。

- [Vue 3.5.22 与 Vant 4.10.2](../modern/package.json) · [源码](../modern/vant.js) · [样式](../modern/bakery.css)
- van-config-provider 局部主题 #ae431f，步进按钮 44px。合计突出，规格及过敏原紧随品名。760px 起商品和自提信息并排，窄端底部留安全区。
- 增至 2 份核对 56 元。提交提示仅剩 1 份，增加键禁用，调回 1 份核对 28 元，重新确认后显示 A16。刷新丢弃演示状态。

[打开页面](../preview/vant/index.html) · [框架指南](../../../references/frameworks/vant.md)
