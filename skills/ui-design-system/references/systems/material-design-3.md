# Material 3 · 从窗口和任务决定窗格

主体系为 Material 时查目标平台组件实现。其他框架可复用下面的适配问题。M3 Expressive 的强调字体、形状和动效按产品选择，检查具体 SDK 和减少动态效果偏好。

## 适配

官方宽度区间按 dp 给出。紧凑 <600，中等 600–839，展开 840–1199，大 1200–1599，超大 ≥1600。先定位系统保留区域、栏与导航，再放主要和辅助窗格。使用全局参考线对齐标题、正文和操作。高度过小时重新评估并排是否合适。

| 窗口变化 | 订单列表的可选响应 |
|---|---|
| 展示或隐藏 | 多出的空间用于状态摘要，窄屏给详情入口 |
| 拆分 | 列表和详情由前后访问切换为并排 |
| 改尺寸 | 控制图片、边距和文字行宽 |
| 移位置 | 操作区移到方便触达的位置，核对焦点顺序 |
| 替换 | 导航栏与侧轨可互换，目的地、选中态和返回行为等价 |

## 组件与样式

基础值 ref → 语义角色 sys → 组件 comp。以实际 SDK 可用层级为准。primary 上放 on-primary，surface 上放 on-surface，避免只换背景。字体按展示、主标题、局部标题、正文和标签分工。

核对可用、禁用、悬停、聚焦、按下、拖动，以及选中叠加聚焦。密度页建议默认 Web 目标至少 48×48 CSS px。小图标可保留较大的操作区。数据密集时先调信息组织，不擅自更改用户密度偏好或压缩触控区。

来源：[入门](https://m3.material.io/get-started) · [断点](https://m3.material.io/foundations/layout/breakpoints/overview) · [栅格](https://m3.material.io/foundations/layout/grids-spacing/grids) · [令牌](https://m3.material.io/foundations/design-tokens/overview) · [颜色](https://m3.material.io/styles/color/roles) · [状态](https://m3.material.io/foundations/interaction/states/overview) · [密度](https://m3.material.io/foundations/layout/grids-spacing/density)
