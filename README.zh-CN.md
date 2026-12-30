<div align="center">

# design-skills

1.16.0 提供可重建的 React 预览，覆盖 28 个场景、深浅主题和三种独立视口。自动页面验收按显式目录、当前包和用户技能目录查找专项规范。

**设计与产品体验技能 — UI 工具、功能设计、导航设计、界面连续性**

[![GitHub](https://img.shields.io/badge/github-full--stack--skills%2Fdesign-skills-green.svg)](https://github.com/full-stack-skills/design-skills)
[![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-兼容-purple.svg)](https://agentskills.io)

[English](./README.md) | 简体中文

[简介](#-简介) ·
[安装](#-安装) ·
[技能列表](#-技能列表) ·
[支持的智能体](#-支持的智能体) ·
[生态](#-生态)

</div>

---

## 📖 简介

**设计工具技能** 是一组 AI 编码智能体技能，属于 [Full Stack Skills](https://github.com/partme-ai/full-stack-skills) 生态，由 [PartMe.AI](https://github.com/partme-ai) 维护。

本包当前注册 **20 个技能**。每个技能是一个独立的 `SKILL.md` 文件，AI 智能体按需加载。

## 📦 安装

```bash
npx skills add full-stack-skills/design-skills
```

或按需安装特定技能：

```bash
npx skills add full-stack-skills/design-skills --skill <skill-name>
```

## 🎯 技能列表 (20)

| 技能 | 描述 |
|------|------|
| `adobe-xd` | Provides comprehensive guidance for Adobe XD including design creation, prototyping, components, and collaboration. U... |
| `algorithmic-art` | Creating algorithmic art using p5.js with seeded randomness and interactive parameter exploration. Use this when user... |
| `brand-guidelines` | Applies Anthropic's official brand colors and typography to any sort of artifact that may benefit from having Anthrop... |
| `canvas-design` | Create beautiful visual art in .png and .pdf documents using design philosophy. You should use this skill when the us... |
| `cross-platform-mvp-ui-alignment` | 对齐多平台 MVP 规格、产品状态、设计语言，并生成相互匹配的 Phone/Tablet UI 资产。 |
| `ui-design-feature` | 将薄需求转化为可观察的功能行为契约，覆盖动作、状态、权限、证据与验收。 |
| `ui-design-nav` | 定义分层导航、路由、激活态、上下文传递、深链与返回契约，防止导航层级漂移。 |
| `ui-design-continuity` | 在已确认界面基线上继续设计，通过固定区、变更预算、局部反馈与差异检查保持连续性。 |
| `ui-design-spec` | 统一入口：通用六项设计工作法，覆盖菜单地图、逐页规格、交互面、流程、独立设计任务、生成校验；执行模式由专业技能和 Harness 承接。 |
| `ui-design-review` | 审查跨规格、导航、任务、提示词与设计资产的一致性，区分机械检查与判断检查，并在证据或权威未解决时阻止提升。 |
| `ui-design-harness` | 以可恢复、证据驱动的运行状态执行设计类 SOP，编排专业技能、工具、审批、纠偏、对账与提升门禁。 |
| `ui-design-theme` | 应用可复用的产物主题。 |
| [ui-design-system](skills/ui-design-system/SKILL.md) | 以实际前端框架、组件版本和主题为准，维护 DESIGN.md 与令牌。含[五种通用业务场景](skills/ui-design-system/examples/business.html)、[五种 Vue 与 uni-app 实例](skills/ui-design-system/examples/vue/index.html)和多视口检查。 [13 个分技术栈业务示例与复验](skills/ui-design-system/examples/stacks/BUILD.md) · [双宿主自动复核与修复后复验](skills/ui-design-system/references/visual-verification.md#自动复核与复验) · [项目自然语言入口](skills/ui-design-system/references/visual-verification.md#自然语言入口) · [自动发现、预览与修复](skills/ui-design-system/references/visual-verification.md#自动发现与预览) · [无项目路由的宿主直测](skills/ui-design-system/references/visual-verification.md#无项目路由的宿主直测) · [可选响应式实测入口](skills/ui-design-system/references/visual-verification.md#只加技能入口不接入用户或项目指令) |
| `remotion` | 使用 Remotion 制作程序化视频。 |
| `ui-design-visual` | 制作高保真 HTML 设计原型。 |
| [ui-design-use](skills/ui-design-use/SKILL.md) | 前端设计统一分流入口，由技能源库维护并供插件按固定版本同步。 |
| [product-interface-spec](skills/product-interface-spec/SKILL.md) | 产品功能、界面、用户流程和任务规格，以及交付校验。 |
| [ui-design-to-image](skills/ui-design-to-image/SKILL.md) | 使用原生 imagegen 或明确选择的生图后端，生成限定范围的 UI 概念图和前端位图素材。 |
| [ui-design-preview](skills/ui-design-preview/SKILL.md) | 同步切页、主题切换与多设备预览对比，附完整可独立运行代码。 |
| `better-icons` | 查找并使用图标。 |

## 🤖 支持的智能体

适用于 [Claude Code](https://code.claude.com)、[Codex](https://developers.openai.com/codex)、[Cursor](https://cursor.com)、[OpenCode](https://opencode.ai)、[Gemini CLI](https://geminicli.com)、[GitHub Copilot](https://github.com/features/copilot)、[Windsurf](https://codeium.com/windsurf) 及 [70+ 其他平台](https://agentskills.io/clients)。

### Claude Code 安装

**方式一：npx skills CLI（推荐）**

```bash
npx skills add full-stack-skills/design-skills
```

**方式二：手动安装**

```bash
git clone https://github.com/full-stack-skills/design-skills.git
cp -r design-skills/skills/* .claude/skills/
```

更多详情请参阅 [Claude Code 技能指南](https://code.claude.com/docs/en/skills) 和 [Agent Skills 规范](https://agentskills.io/)。

## 🌐 生态

| 资源 | 链接 |
|------|------|
| **Full Stack Skills** | [github.com/partme-ai/full-stack-skills](https://github.com/partme-ai/full-stack-skills) |
| **全部技能组** | [github.com/full-stack-skills](https://github.com/full-stack-skills) |
| **Agent Skills 规范** | [agentskills.io](https://agentskills.io) |
| **Skills CLI** | [github.com/vercel-labs/skills](https://github.com/vercel-labs/skills) |

## 📄 许可证

Apache 2.0 — 详见 [LICENSE](LICENSE)。

第三方组件归属声明：详见 [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md)。
