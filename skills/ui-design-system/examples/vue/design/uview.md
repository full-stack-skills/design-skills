# 驿站快件核销

驿站员工核对货架、运单尾号和取件码。演示分为核对与交付两步，页面条纹仅作装饰，不包含真实包裹数据。

- [uview-ui 2.0.38](../uni/package.json) · [页面](../uni/pages/index/index.vue) · [端配置](../uni/manifest.json) · [easycom](../uni/pages.json)
- HBuilderX Vue 2 编译器生成 H5，页面实际读取 Vue 2.6.11。使用 u-input、u-button，主色 #086283，高 48px。transformPx 为 false，36rpx 用于左右留白，标题为 30px。700px 起货架与核对区并排。
- 先输 1234，提示错误且保留输入。换为演示码 3716，核对后遮蔽数字，点击确认交付后显示结果。再次操作需要重置。H5 预览不包含真实物流、扫码和终端校验。

[打开页面](../preview/uview/index.html) · [框架指南](../../../references/frameworks/uview.md)
