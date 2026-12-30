# 如何从六套规范中选择

先看项目实际使用的组件、平台和主题，再根据用户任务选主体系。品牌、信息密度或输入方式会改变取舍。以下场景是选型建议，链接指向原厂依据。文中 px、pt、dp 保留来源单位，不把设备类型直接换算成网页断点。

| 参考与适用场景 | 直接影响实现的规则 | 验收时重点看 |
|---|---|---|
| [Apple HIG · Layout](https://developer.apple.com/design/human-interface-guidelines/layout) · Apple 生态、内容阅读 | 主内容沿阅读起始端排列，相关控件靠近，用缩进表达从属。使用平台安全区、布局指南和可用窗口，次要操作渐进展开。 | 动态字体、横屏、分屏、从右至左排版，工具条不能挡住内容。不为 HIG 捏造统一 Web 栅格。 |
| [Material Design 3 · Breakpoints](https://m3.material.io/foundations/layout/breakpoints/overview) · Android 与多窗口应用 | 可用宽度分界为 600、840、1200、1600 dp。依次考虑紧凑、中等、展开、大、超大布局。空间变宽时按任务决定要展示、拆分、缩放、移动或替换的区域。 | 列表与详情从单窗变双窗时保留选中项。底部导航和侧边栏必须提供等价入口。窄高窗口单独测试。 |
| [IBM Carbon · Spacing](https://www.carbondesignsystem.com/building-blocks/foundations/spacing/overview) · 企业数据与密集操作 | spacing-01 至 13 的 px 对照为 2、4、8、12、16、24、32、40、48、64、80、96、160。细节、组件和版块区分尺度，用同一组令牌处理内外间距。 | 比较行内图标、表格工具栏、筛选区与结果区之间的距离。高密度也要能认出分组。 |
| [Microsoft Fluent 2 · Layout](https://fluent2.microsoft.design/layout) · 办公工具、检索面板 | 4px 基准，2、6、10 是图标等对齐微调值。列、沟槽、外边距分工，常用 12 栏可按内容分组。用空白体现关系强弱。 | 同一层工具共用高度、基线和间距。缩窗时改变分组、边距和位置，保留主要动作。 |
| [Ant Design · Layout](https://ant.design/docs/spec/layout/) 与 [Grid](https://ant.design/components/grid/) · 表单、后台、SaaS | 24 栏，示例跨度 24 → 12 → 8。默认 sm/md/lg/xl/xxl 下限为 576/768/992/1200/1600px，6.3.0 起增加 xxxl 1920px。以安装版本和主题覆盖为准。 | 侧栏展开后核实剩余宽度；避免嵌套 Row 重复边距，表单标签、输入和错误提示对齐。 |
| [Atlassian · Spacing](https://atlassian.design/foundations/spacing/) · 项目管理和多页协作 | 8px 对应 space.100，space.050 为 4px，space.200 为 16px。按角色引用令牌；紧凑元素、容器和版块分层。 | 在看板、详情、弹窗中对照同一动作的间距与位置。优先使用现有布局原语。 |

## 跨体系借鉴的边界

| 项目 | 主体系的决定 | 可借鉴的原则 |
|---|---|---|
| 移动端或个人网站 | Apple 原生优先 HIG，Android 优先 M3；个人站先看内容和品牌 | 借鉴另一方的阅读顺序或窗格重排，不把 dp 当作 pt 或 CSS px |
| 管理后台 | 已有 Ant 时让主题、Grid 与组件控制尺寸，已有 Carbon 则反向沿用 | 借鉴数据分组和密度检查，不叠加两套栏数 |
| 办公协作 | 已用 Fluent 的工具用 Fluent 间距，已用 Atlassian 的产品用其空间令牌 | 借鉴跨页一致性检查，不并列维护两个同义变量 |

遇到冲突时记录具体组件、两处原值、采用的主题键和受影响宽度。例：项目已将 Ant 的 md 改为 820px，则在 819/820px 检查换行，不能用默认 768px 的截图代替。

## 按需深入

先按[实际项目](project-discovery.md)定位前端框架。组件和主题实现由当前框架决定，以下资料仅对尚未确定的设计决定提供参考。外部链接保留原厂来源，案例数值均需按版本核实。

- [Apple HIG](systems/apple-hig.md) · 信息优先级、安全区、动态字体、材质。
- [Material 3](systems/material-design-3.md) · 窗格、状态、交互目标、角色映射。
- [IBM Carbon](systems/ibm-carbon.md) · 数据扫描、Stack 和 2x 栅格。
- [Fluent 2](systems/microsoft-fluent-2.md) · 混合布局、对齐、窗口重组。
- [Ant Design](systems/ant-design.md) · 企业表单、24 栏、版本兼容。
- [Atlassian](systems/atlassian-design.md) · 布局原语、阅读宽度、视觉节奏。
