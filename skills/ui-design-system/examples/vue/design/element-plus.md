# 维修派单

调度员核对预约时段和地址，再选择一位水电维修员。离线模拟陈然档期被占，防止在冲突后误发原指派。

- [Vue 3.5.22 与 Element Plus 2.14.10](../modern/package.json) · [源码](../modern/element-plus.js) · [样式](../modern/dispatch.css)
- ElConfigProvider 选择 large。局部 --el-color-primary 为 #006b61，禁用为 #527d78。人员单选区高 48px，主操作高 46px，禁用原因写在按钮上方。
- 820px 起工单和派单并列。先选陈然，确认触发冲突，原选项失效。改选吴青，宽窄往返后确认，工单状态和派单结果同时更新。重置恢复初始档期。

[打开页面](../preview/element-plus/index.html) · [框架指南](../../../references/frameworks/element-plus.md)
