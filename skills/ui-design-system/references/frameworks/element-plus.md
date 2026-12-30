# Vue 3 与 Element Plus

从 createApp、组件自动导入配置、局部 el-config-provider 和 CSS 命名空间确认使用范围。核对是否已有 Sass 构建、按需样式、暗色和密度选项。

## 布局与交互

- 先确认表单容器可用宽度，单选组按最宽文案决定换行。让标签与点击面组成整体，避免只靠小圆点命中。桌面并列任务与处理区，窄屏按任务、约束、动作顺序展示。
- 全局或局部 size 常见 large/default/small。选项 value 与展示文案分离。2.6.0 起 Radio 支持 value，旧项目按锁定版本保留绑定语义。表单禁用态与单选项禁用原因要分别可读。
- 局部主题跟随实际命名空间，自定义 --el-color-primary 时核对 light、dark 派生变量及其悬停、选中、禁用态。若在 Sass 层生成主题，复用已有变量模块。弹层被传送到 body 时实测继承链，需要时使用库提供的挂载和类名配置。
- 异步冲突使选项失效时，清除该选择并解释原因，保留其余条件。禁用按钮不依赖颜色单独说明原因。

## 复验

检查首次禁用、选人启用、失败后恢复禁用和改选成功。分别量按钮背景、描边和文字，避免对所有状态断言同一个主色。缩窗后保持选中项。

[主题](https://element-plus.org/zh-CN/guide/theming) · [全局配置](https://element-plus.org/zh-CN/component/config-provider) · [单选](https://element-plus.org/zh-CN/component/radio.html) · [派单案例](../../examples/vue/design/element-plus.md)
