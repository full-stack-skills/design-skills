---
name: ui-design-preview
description: "用户需要跨端预览时使用。例如“检查预约详情在三种屏幕的状态同步”。Build runnable local UI previews with synchronized page/theme switching and fixed device viewports. Use for interactive prototype previews, Phone, Tablet and Desktop comparisons, independent side-by-side review, and portable preview delivery."
license: Apache-2.0
---

# UI Design Preview

随包 React 示例可用 Python Playwright 运行 `assets/device-preview/frontend/verify_antd.py --channel chrome`。默认将验收结果写入独立临时目录，可用 `--output` 指定包外目录。

独立的交互预览与多设备对照技能。页面制作、视觉批准和真实业务验收分别记录。不要把桌面截图缩小后冒充移动布局。

## When to use

用于已有 UI 的交互预览、Phone / Pad / Desktop 布局比较、深浅主题对照、操作同步和可携带静态交付。

## How to use · Workflow

1. 读取已有页面、批准规格、视口和输出位置，保护未提交修改。先备份当前实现，不重复创建产品需求。
2. 整体复制 [完整案例](assets/device-preview/review.html) 所在目录。当前实现使用 React、Ant Design 和 Ant Design Mobile；源码与构建产物都在包内。
3. 在 `frontend/src/data.js` 注册场景，在 `store.js` 管理共享状态；设备采用独立固定逻辑视口，外层只调整展示缩放。布局可不同，功能入口必须一致。
4. 执行 `python3 serve.py --port 8872`，打开输出地址。当前静态产物可直接运行，不依赖 Node 服务器或 CDN。修改源码时在 frontend 执行 npm ci 和 npm run build。
5. 实际操作两端：导航、弹窗、文本、枚举、开关、演示保存；关闭联动独立编辑，重新开启采用最近操作端。敏感凭据和文件内容不共享，不回放真实业务写操作。
6. 在已安装 Playwright / Chrome 的环境运行 `python3 frontend/verify_antd.py --url <当前评审地址>`。核验构建产物，而非只检查开发服务器。新项目更新断言后再验收，不沿用案例通过结果。
7. 验证通过后运行 frontend/publish.mjs 发布静态入口；更新 SHA256SUMS。交付入口、源码、构建产物、场景清单、截图及实际验证边界。

## 操作合同

- 顶部控制统一页面和主题；单端控制在联动开启时传播到另一端。
- 两端共用普通草稿、枚举选择、开关、弹窗及本地演示数据状态。
- 独立模式两端隔离；重新联动以最近操作端为准。
- URL 只记录导航、主题和联动状态，不记录表单、密钥或业务数据。
- 密钥仅保留在各端组件内存；文件仅共享预览名称；真实提交、安装、上传、模型调用不得由评审同步触发。
- 动态应用构建后交付静态 HTML/JS/CSS，浏览器仍能执行交互。静态交付不等于截图或无交互页面。

## Validation checklist

- [ ] 项目外复制目录可独立运行，资源无 404、无外部 CDN 依赖。
- [ ] Phone 390×884、Pad 768×1024 布局分别成立；Desktop 1280×1024 按需求验证。
- [ ] 标准组件和统一主题 token，字号、间距、焦点和滚动不裁切。
- [ ] 两端入口对齐，输入、清空、选择、开关、演示保存与独立/重新联动有效。
- [ ] 深浅主题所有注册场景无脚本异常和横向溢出。
- [ ] 真实后端未接入部分有明确说明，不把模拟成功当作生产验证。

## Troubleshooting

先核对构建、相对资源路径、组件容器和状态来源。端口占用换空闲端口，不杀未知服务。浏览器工具或构建依赖缺失时记录 NOT_VERIFIED，不静默安装全局工具。弹窗必须位于对应设备容器中，不能渲染到评审器外层。新场景以共享状态接入，不恢复 DOM 点击转发。

## Output contract

提供 preview_url、source_directory、静态产物目录、场景/设备/主题清单、备份和 SHA256、实际截图、验证结果及未接入能力。源码存在与构建成功不能替代浏览器验收。

## References

- [运行方法](references/preview-method.md)
- [完整案例说明](assets/device-preview/README.md)
- [React 源码说明](assets/device-preview/frontend/README.md)
- [来源记录](assets/device-preview/SOURCE.md)
- [浏览器验证](assets/device-preview/frontend/verify_antd.py)

## Examples

复制完整目录，运行 serve.py。在子智能体页从 Phone 新建，输入名称，确认 Pad 同步；从 Pad 保存，两端目录显示新增项。关闭联动后独立输入，再开启验证最近端覆盖。模型页测试手填及成功/空/失败获取流程，保留示例数据说明。

## Keywords

React, Ant Design, Ant Design Mobile, UI preview, synchronized preview, static build, 多设备对照, 操作同步, 静态交付

## 现场问答 · 跨端预览

- “请检查预约详情在三种屏幕的状态同步。”
- “手机切到失败态而桌面仍显示正常，帮我核对原因。”
- “请把跨端预览的依据整理成团队复核表。”

### 快速入门与能力边界

| 判断 | 本次任务的处理方式 |
|---|---|
| 擅长处理 | 复现入口、切换视口、对照交互状态。多项请求先确认对象，再处理依赖该对象的任务 |
| 需要材料 | 入口路由、视口和同一份演示数据。涉及复验时另附期望界面状态。可先用脱敏样本演练，缺少真实条件时明确列出影响 |
| 不适用 | 缩放同一张截图冒充响应式验收、把模拟数据当真机结果、发布预览到公网。分别渲染并实际触发相同操作 |

**验证示例**　同一预约在三种尺寸都要实际触发失败态，单独记录桌面端未同步的问题。

**Q1：什么时候使用？** 需要跨端预览时。先核对入口路由、视口和同一份演示数据，沿用上文规定的触发条件和授权范围。

**Q2：遇到「手机切到失败态而桌面仍显示正常」怎么办？** 在同一页面标识下逐端核对状态、时间和可交互内容。

**Q3：输入不全如何继续？** 标明假设，先列已确认事实和缺失材料。只在目标或权限不确定时暂停依赖该条件的操作。

**Q4：哪些操作不适用？** 不要缩放同一张截图冒充响应式验收。分别渲染并实际触发相同操作。常见错误见[反模式](references/anti-patterns.md)。

**Q5：个人和团队如何选择输出？** 个人可只要结论和下一步，团队可指定按对象列出输入、观察、判断依据及复验条件。

**Q6：如何安全交接？** 只保留脱敏的定位信息和必要证据，不记录凭据。跨版本或宿主复验时加载[进阶问答](references/faq-deep.md)。

## 禁止行为

- 禁止笼统追问。若材料有缺口，先交付注明假设的可用部分，再按实际缺项提示“需要补充以下材料”，只列缺少的入口路由、视口和同一份演示数据。
- 不得缩放同一张截图冒充响应式验收。不披露敏感原文，不把未核实的内容写成事实。见[请求与答复示例](references/examples.md)。

## 从当前材料判断下一步

先定位页面路由，分别打开独立的手机、平板、桌面预览。用同一测试记录切换加载、成功、空态和失败，对照三端业务状态是否同步。滚动位置、展开项等视口局部状态单独核验。只读观察不修改布局。未渲染的尺寸单列。

## 多端预览操作单

以下三端检查适用于明确要求联动的项目。内置案例默认对照 Phone 和 Pad，桌面端需按目标项目接入。先列出场景约定的共享状态与各端局部状态，例如联动弹窗可共享，独立抽屉与滚动位置各自保留。

For a three-device review, connect the actual desktop view alongside the phone and tablet. The bundled two-device example alone cannot verify desktop behavior. Define which states are shared before testing. A linked dialog may be shared while device-local drawers and scroll positions stay independent.

先打开同一已确认版本和同一条记录，再切换页面核对三端路由和当前对象。分别在手机、平板、桌面设置不同滚动位置和展开项。通过授权的预览数据改变一次业务状态，检查三端同步且各端滚动、展开互不影响。模拟一个视口超时，恢复后重试并检查迟到响应不覆盖新状态。只核对现有布局，缺少预览时列出待测项。

## 没有运行权限时的交付示范

> 先索取入口和同一份演示数据。手机、平板、桌面打开同一记录，切换页面检查路由，分别滚动与展开，再在一端改变业务状态。三端状态应同步，滚动与展开各自保留。模拟一端超时后重试，旧响应不得覆盖。只核对，不改布局。

把上述操作作为待验步骤交给值班人员。没有预览证据时不宣称已同步。

### 预览联动的判定

先让三个视口的抽屉开关和滚动位置故意不同，再改一次共享业务数据。通过条件为三端读到同一业务结果，同时各端分别保有原来的抽屉和滚动位置。
