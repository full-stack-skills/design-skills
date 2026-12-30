# Ant Design · 业务工作区

先区分 React antd、Ant Design Vue 和 antd-mobile。以下 API 只按对应 React 版本使用。画板 1440px 与内容 1168px 是官网示例。交付应写清可伸缩区域、沟槽、跨度与首尾列。

## 实现

- 左右布局先扣导航和面板，上下布局先确定最小外侧空间。8px 为布局基础，8/16/24 可表达纵向分组。24 栏中的 24、12、8、6 分别对应一、二、三、四等分。Row 负责沟槽，Col 负责跨度。核对 Row 负边距和父级 padding，避免向页面泄漏或重复留白。
- 常用下限 sm 576、md 768、lg 992、xl 1200、xxl 1600px，xs 为较窄区间。xxxl 1920px 从 React antd 6.3.0 提供。主题可能覆盖断点，核对安装版本的类型和运行结果。列间距可按断点设置，区间内栏宽可变、沟槽稳定。
- React antd 5 示例使用 ConfigProvider 和 theme.useToken()，Seed 经算法派生 Map 和 Alias；组件局部设置另查对应 Component Token。Mobile 在自身作用域复用 CSS 变量。Vue 版查看其组件、插槽和主题接口。

## 检查

横排表单对齐标签末端和输入起点，窄列允许上标签。可比较金额列按末端对齐并保持业务精度；单号按文本处理。测试长标签、行内错误、无结果、折叠导航、确认返回和重复提交。表格转卡式布局时保留字段名称和操作对象。

来源：[布局](https://ant.design/docs/spec/layout/) · [间距](https://ant.design/docs/spec/proximity/) · [对齐](https://ant.design/docs/spec/alignment/) · [5.x 栅格](https://5x.ant.design/components/grid/) · [当前 Grid](https://ant.design/components/grid/) · [主题](https://ant.design/docs/react/customize-theme/) · [Mobile 主题](https://mobile.ant.design/guide/theming/)
