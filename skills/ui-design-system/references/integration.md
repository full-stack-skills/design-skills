# 与设计工作流配合

仅在已有相应技能、且任务需要时交接。独立安装无需依赖下表。安装命令只供明确授权时使用。

| 已有技能 | 输入或返回内容 | 单独获取 |
|---|---|---|
| ui-design-use | 设计体系请求交给本技能，沿原入口返回 | `npx skills add full-stack-skills/design-skills --skill ui-design-use` |
| ui-design-spec | 接收角色、页面和状态，不重定义需求 | `npx skills add full-stack-skills/design-skills --skill ui-design-spec` |
| ui-design-theme | 读取品牌与字体角色，将其映射到框架主题 | `npx skills add full-stack-skills/design-skills --skill ui-design-theme` |
| ui-design-continuity | 接收固定区域与允许调整部分，返回差异 | `npx skills add full-stack-skills/design-skills --skill ui-design-continuity` |
| ui-design-visual | 提供组件、令牌、容器行为，接收实际路由 | `npx skills add full-stack-skills/design-skills --skill ui-design-visual` |
| ui-design-preview | 提供目标视口、可同步状态与本地样例 | `npx skills add full-stack-skills/design-skills --skill ui-design-preview` |
| ui-design-review | 提交规范、版本、截图、实测、限制供独立复核 | `npx skills add full-stack-skills/design-skills --skill ui-design-review` |
| ui-design-harness | 按父任务原标识返回，沿用现有进度和决策 | `npx skills add full-stack-skills/design-skills --skill ui-design-harness` |

示例交接：订单列表保留原查询和授权，使用现有 React antd 主题。桌面表格在窄容器转为逐单排列。复核人在相同数据下检查金额、状态、勾选和出库确认，不能用另一份速查页的截图代替。

专项组件、图表、状态管理和桌面宿主按[版本矩阵](stack-matrix.md)确认分工。

## 默认宿主与项目路由

首次先在无项目路由的环境验证。不要调高技能预算、改默认模型或工具权限来证明正常触发。描述相近的技能较多时，安装成功不保证被选中。按工具事件分别记录主技能、专项正文、实际截图与看图结果。单纯读取同名材料不等于调用主技能。

用户明确需要项目级固定路由时，可将本技能 assets/project-routing.md 的适用段落合并至应用自己的 AGENTS.md，Claude Code 在 CLAUDE.md 复用同一段或按已有约定导入。保留原有指令。仅授权安装主技能时不写项目文件。未安装本技能时可单独获取 `npx skills add full-stack-skills/design-skills --skill ui-design-system`。此模式属于项目规则辅助，需与纯宿主自然触发单独验收。

## 项目路由

在目标应用目录启动新会话。先读已有项目规则，将下述挂载示例替换为本机已加载技能的实际目录。仅在用户要求集成时运行第二条命令。

```sh
python3 /mnt/skills/user/ui-design-system/scripts/project_routes.py "$APP"
python3 /mnt/skills/user/ui-design-system/scripts/project_routes.py "$APP" --apply
```

检查返回 0 表示已同步，1 表示待写入，2 表示冲突或参数错误。保留原有业务规则。新建 CLAUDE.md 默认导入 @AGENTS.md，已有独立文件增量维护同一规则。若文件有手改标记，先合并差异，不覆盖。检查通过仅说明文本齐全。

从应用目录分别启动默认宿主新会话，询问“手机上标题挤不挤”“发版前帮我检查缩窗后的排版”。不点名技能。核实 Codex 读到主技能正文，Claude Code 成功启动 Skill，再核实实际读到的版本、设计依据与 guides 内容。另问包名作为负例。单独记录采集、原图复核、受限与交接，不将外部复核算作原宿主成功。

### 检查项与实际验收分开

当两个宿主可访问的专项不同时，可在应用 AGENTS.md 受管片段外附上当前入口、设计文件具体段落和已核实的专项摘记，注明适用版本与实际约束。只问检查项时优先在项目内完成。注明使用摘记的范围，不能据此声称调用了专项。若版本或入口改变，重新识别后更新。完整交接使用本轮实际匹配的 guides，见[自动复核与复验](visual-verification.md#自动复核与复验)。不得从 Git 状态或上次会话选择交接目录。
