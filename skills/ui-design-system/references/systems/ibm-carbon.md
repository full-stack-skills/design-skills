# Carbon · 让数据易于比较

从“哪些值需要同时看”决定表格、列表或图表的空间。表内可以密集，筛选、结果与批量操作之间留出清晰边界。复用当前 Carbon 组件的密度和令牌。

## 间距与 2x Grid

spacing-01 到 spacing-13 依次对应 2、4、8、12、16、24、32、40、48、64、80、96、160px。基础档位稳定，断点改变时可以换用另一档。父级 Stack 管同级的水平或垂直间隔，子项管内部 padding。不要让相邻子项分别承担同一段留白。

2x Grid 使用 8px 几何基础单元。按专门的 Grid 文档选择默认列数，Spacing 页中 gutter 的 12 栏描述不能代替项目栅格。

| 起点 px | 列数 | 默认内边距 / 外边距 px |
|---|---|---|
| 320 | 4 | 16 / 0 |
| 672 | 8 | 16 / 16 |
| 1056、1312 | 16 | 16 / 16 |
| 1584 | 16 | 16 / 24 |

区间内列宽按可用空间变化。固定区域用于稳定工具，流动区域容纳主要数据。若已有历史栅格，查现用布局及组件模式后处理。

**验收**：选择同一组数据，比较宽窄窗口下筛选范围、金额精度、表头与单元格对齐、勾选反馈、批量操作可达性。允许的表内滚动应可键盘访问，页面自身不应横向滚动。切换密度不能改变数据或选中行。

来源：[间距与 Stack](https://www.carbondesignsystem.com/building-blocks/foundations/spacing/overview) · [2x Grid](https://www.carbondesignsystem.com/building-blocks/foundations/2x-grid/overview) · [栅格应用](https://www.carbondesignsystem.com/building-blocks/foundations/2x-grid/guidelines)
