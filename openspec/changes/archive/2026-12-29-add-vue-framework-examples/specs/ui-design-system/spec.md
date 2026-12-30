## ADDED Requirements

### Requirement: Vue 组件库和跨端实现
Skill MUST 分别指导 Vue 2 + Element UI、Vue 3 + Element Plus、Ant Design Vue、Vant 和 uni-app + uView 的布局、主题、组件、交互和验收，提供五个可实际运行的业务示例。

#### Scenario: 组件与框架选择
- **WHEN** 用户在任一目标框架中开发界面
- **THEN** 按运行版本核实组件 API、主题入口、单位、弹层与响应式约定，避免跨库照搬

#### Scenario: 框架运行验证
- **WHEN** 对五个示例进行复验
- **THEN** 在三种视口验证真实框架组件、业务提交和异常恢复，截图复核并修复溢出和交互问题，保留旧示例行为

#### Scenario: uni-app 运行端
- **WHEN** 对 uView 进行验证
- **THEN** 使用 uni-app 编译产物验证交互，注明实测目标及未测平台
