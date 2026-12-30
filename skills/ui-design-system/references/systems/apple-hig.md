# Apple HIG · 保持任务上下文

适用于 Apple 平台以及需要借鉴其信息组织方式的页面。具体实现先读目标平台组件指南。Web 不能从 iOS 直接推导字号、触控区或断点。

## 决策顺序

| 原则 | 转成问题 |
|---|---|
| 目的、简洁 | 用户下一步需要什么信息？低频设置可否按需展开？ |
| 自主、责任 | 取消、错误恢复和权限影响是否清楚？是否收集了无关信息？ |
| 熟悉、灵活 | 是否沿用平台约定？分屏、键盘及阅读方向改变后入口还在吗？ |
| 工艺、愉悦 | 对齐和反馈是否自然？移除动画后操作结果是否依然清楚？ |

按阅读起始方向放置最重要的内容。用共同起点和缩进表达层级。全幅背景可延伸到导航下方，主要内容、返回与提交操作避开遮挡和安全区。平台有水平、垂直尺寸类别时，依据可用空间判断紧凑或常规布局。切换窗口或导航表现形式时保留选中对象和编辑位置。

## 字体与功能层

- 先用系统文本样式。字体增大时增高行、允许标签换行、横排转纵排，并放大表达含义的图标。自定义字体也要支持放大与粗体偏好。
- 可访问性页列出的 iOS/iPadOS 默认控件为 44×44 pt，表中最小值为 28×28 pt。macOS 对应 28×28、20×20 pt。避免将最小值作为常规目标。用户放大文字和相邻控件误触另验。
- 语义前景和背景配对。支持的系统上优先由系统导航或控件提供 Liquid Glass。内容层通常使用常规材质。降低透明度、增强对比度或背景图变化时仍要可读。

**预约示例**：大字模式下场次可以减列，保持日期、价格、已满说明和确认入口。提交冲突后保留日期并指出失效时段。iOS 实际运行再检查 Dynamic Type、VoiceOver 和安全区。

来源：[设计原则](https://developer.apple.com/design/human-interface-guidelines/design-principles) · [布局](https://developer.apple.com/design/human-interface-guidelines/layout) · [排版](https://developer.apple.com/design/human-interface-guidelines/typography) · [可访问性](https://developer.apple.com/design/human-interface-guidelines/accessibility) · [材质](https://developer.apple.com/design/human-interface-guidelines/materials)
