# 从具体组件追到令牌

| 实际方案 | 先找 | 修改位置 |
|---|---|---|
| React antd 4 | 已编译 CSS、Less 或项目主题入口 | 沿用 4.x 尺寸与样式，不引入其他版本的算法 |
| Layui Vue / BootstrapVueNext | 实际包样式、公开组件属性、Bootstrap 5 变量 | 先找原有切换方式，单独核对悬浮、焦点与禁用 |
| Avue | option、插槽、底层 Element 主题 | 先按配置表达尺寸，确认表格、弹层和输入框继承 |
| 图表与桌面 | [业务状态、图表和窗口](page-patterns.md) | 将色值与字号解析给绘图库。窗口边界单独验证 |
| React antd 5 | ConfigProvider、theme.useToken、局部组件主题 | 品牌意图优先 Seed，检查派生的 Map、Alias；局部改公开组件令牌 |
| antd-mobile | 实际导入的移动组件、当前主题变量与弹层作用域 | 如示例用 --adm-color-primary 和按钮公开变量 |
| Vue + Element Plus | 项目的主题入口、命名空间、Sass 或已生效 CSS 变量 | 沿用[该版本主题能力](https://element-plus.org/en-US/guide/theming)，不使用 React Provider |
| Vue + Vant / Ant Design Vue | 版本、全局注册与局部配置、弹层挂载位置 | 以本库公开能力和实际端样式为准 |
| UniApp / uView 系列 | 编译端、easycom、样式入口、全局配置与单位 | 分端验证，不把当前 H5 编译结果当原生 |
| Fluent / Material | Global→Alias 或 ref→sys→comp | 只映射实际实现暴露的层 |
| 原生且无主题 | 项目已有 CSS、设计约定 | 按需采用[示例 CSS](../assets/tokens.css) |

见 [Vue 组件库实测映射与案例](vue-frameworks.md)。例如 Element Plus 分开核对主色和禁用派生色。Ant Design Vue 检查弹窗是否继承当前主题。uni-app 额外检查编译后的实际尺寸。

以「角色 → 框架键 → 作用域 → 当前值 → 渲染证据」记录。例：出库按钮使用 antd 5 的 colorPrimary，由局部 ConfigProvider 定义，外壳从 useToken 读取同一色值。Mobile 的确认按钮从自身变量取色，不共用 React 桌面主题。

原生示例中 --space-2 → --space-inline，--accent → --button-fill。主题改变时检查前景配对。基础尺度保持稳定，页面边距和沟槽在布局条件切换时改映射。普通 CSS 媒体条件不能直接使用 var()。改动前列出其他消费者；只改一个页面时不要污染全局主题。
