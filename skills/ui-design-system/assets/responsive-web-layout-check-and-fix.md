---
name: responsive-web-layout-check-and-fix
description: "手机上挤吗、标题和按钮挡不挡、网页排版修一下、实际打开看看，检查手机平板电脑并截图。Check responsive web layouts and fix visual issues. 只查命令、依赖或咨询方案不使用。"
---

# 网页响应式检查与修复

这是已有网页实测的发现入口，不独立操作项目。用户只问依赖、启动命令或方案时退出。其他情况下一步立即加载 **`ui-design-system`**，不要先查项目、启动预览或另选浏览器技能。

- Claude Code 下一项工具仅调用 Skill，参数 skill 为 `ui-design-system`。等它返回后执行主技能的直接验收流程。拒绝时停止。
- Codex 下一项命令单独读取技能列表中 `ui-design-system` 的 SKILL.md，按其自动预览、规范读取和逐图复核流程执行。
- 主技能缺失时说明缺口。仅在用户要求安装时使用 `npx skills add full-stack-skills/design-skills --skill ui-design-system`。
