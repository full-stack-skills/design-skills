# CLAUDE.md

## Project

`design-skills` — curated collection of 20 registered Agent Skills for AI coding agents (Claude Code, Codex, Cursor, etc.). Part of the [Full Stack Skills](https://github.com/partme-ai/full-stack-skills) ecosystem by PartMe.AI. Apache 2.0 licensed.

## Skills

| Skill | Directory | Purpose |
|-------|-----------|---------|
| `adobe-xd` | `skills/adobe-xd/` | Adobe XD UI/UX design, prototyping, components, collaboration |
| `algorithmic-art` | `skills/algorithmic-art/` | p5.js generative art with seeded randomness, flow fields, particles |
| `brand-guidelines` | `skills/brand-guidelines/` | Apply Anthropic brand colors/typography to artifacts |
| `canvas-design` | `skills/canvas-design/` | Visual poster/design creation as .png or .pdf |
| `cross-platform-mvp-ui-alignment` | `skills/cross-platform-mvp-ui-alignment/` | Align multi-platform MVP specs, product states, design language, and Phone/Tablet UI assets |
| `ui-design-feature` | `skills/ui-design-feature/` | Turn feature intent into observable product behavior contracts before UI/implementation |
| `ui-design-nav` | `skills/ui-design-nav/` | Define navigation scopes, routes, activation, deep links, context, and return contracts |
| `ui-design-continuity` | `skills/ui-design-continuity/` | Continue approved UI families with explicit change budgets and scoped feedback |
| `ui-design-spec` | `skills/ui-design-spec/` | Unified entry: spec mode owns complete functional design packages; execution mode hands selected workflows to Harness |
| `ui-design-review` | `skills/ui-design-review/` | Audit cross-artifact design consistency and promotion evidence |
| `ui-design-harness` | `skills/ui-design-harness/` | Execute profile-driven, resumable design SOP runs with evidence, approvals, reconciliation, correction gates, and persistent run state |
| `ui-design-theme` | `skills/ui-design-theme/` | Apply reusable artifact themes. |
| `ui-design-system` | `skills/ui-design-system/` | Select a frontend design system, map tokens and verify responsive pages. |
| `remotion` | `skills/remotion/` | Create programmatic videos with Remotion. |
| `ui-design-visual` | `skills/ui-design-visual/` | Create high-fidelity HTML design prototypes. |
| `ui-design-preview` | `skills/ui-design-preview/` | Synchronize pages and themes across device previews. |
| `ui-design-use` | `skills/ui-design-use/` | Route frontend design tasks to source-managed specialists |
| `product-interface-spec` | `skills/product-interface-spec/` | Product interface specifications and delivery validation |
| `ui-design-to-image` | `skills/ui-design-to-image/` | Generate UI concept images and frontend raster assets through an available, authorized image backend. |
| `better-icons` | `skills/better-icons/` | Find and use icons. |

## Directory Structure

```
skills/<skill-name>/
  SKILL.md          # YAML frontmatter + markdown body (loaded on-demand by agents)
  LICENSE.txt       # Per-skill license
  agents/           # Optional client-facing metadata (for example, Codex UI metadata)
  references/       # Optional detailed workflows, contracts, and FAQs loaded on demand
  templates/        # Optional: code templates (algorithmic-art)
  canvas-fonts/     # Optional: bundled .ttf fonts (canvas-design)
.claude-plugin/
  plugin.json       # Plugin manifest listing all skills
```

## SKILL.md Authoring Conventions

- **Frontmatter** (YAML): `name`, `description`, `license` are required. `description` should include trigger conditions (when to invoke).
- **Body sections**: "When to use this skill", "How to use this skill", "Best Practices", "Keywords".
- **Language**: English primary; Chinese content is acceptable alongside English.
- **Assets**: Bundle fonts, templates, or other resources alongside the SKILL.md within the skill directory.
- **Philosophy-driven skills** (`algorithmic-art`, `canvas-design`): two-phase approach — first generate a creative philosophy/manifesto, then execute it in code/canvas.

## Key Files

| File | Purpose |
|------|---------|
| `README.md` / `README.zh-CN.md` | Bilingual project documentation |
| `.claude-plugin/plugin.json` | Plugin manifest — update when adding/removing skills |
| `docs/superpowers/plans/2026-09-11-design-skills-history.md` | Completed historical task ledger reconstructed from Git commits |
| `LICENSE` | Apache 2.0 |

## Plugin Manifest

`plugin.json` maps skills to their directories via the `skills` array. When adding a new skill, register it there:

```json
{
  "name": "design-skills",
  "skills": [
    "./skills/<new-skill>"
  ]
}
```

## Install

```bash
npx skills add full-stack-skills/design-skills
```

<!-- ui-design-system:start c4b367de8c3bce1d1f74bd96fee1bff8cd31f324f9200b66d26f00fa8ba9b3bb -->
## 前端页面开发与验收

- “首页手机上挤吗”“窄一点会挡住吗”“改完再看看”“同事看过了，还有什么要改”等前端页面检查、复查、交接前端原图、回读逐图反馈（含只读 brief.json 和 receipt.json）、新建或修改真实前端页面，或只读检查手机适配、排版、间距、可读性、截图和上线效果时，在查看材料前先加载 `ui-design-system`。Claude Code 第一个工具必须用 Skill 工具调用 `ui-design-system`，不要直接跨目录查找技能文件。Codex 先读技能列表中该名称对应的 SKILL.md。仅查询包名、运行命令、后端或非页面任务不触发。缺少技能时说明缺口并按项目规范继续，不自动安装。
- 页面验收先读设计依据。只有用户或本轮自动流程明确指定路径才算交接。不得从 Git 状态、历史或目录猜测批次。若已提供交接材料，Claude Code 用 Read 直接读指定的 brief.json，Codex 直接打开该文件。禁止先用 ls、find、搜索父目录等方式定位已给出的文件。无论材料是否齐全都要先加载主技能。依次核对 rules 与 guides 的每一项正文，包含用户只问结论或复查时。每条按编号引用具体约束，缺项就说明待补。仅在指定的交接目录内完成只读验收，不查其他源码、配色或目录。只问已有反馈时，Claude Code 只用 Read 各读一次这两份 JSON，不调用 Bash、搜索、重算摘要或查看图片。Codex 只读这两份材料。回读 receipt.json 时注明原复核宿主，接收意见不等于亲自看图。
- 复核按 SHA-256 去重。指定代表图时只开代表图，每张一次，同内容文件引用代表图，保留各自测量。发起交接和回读都不开图。已在自动流程内不得再启动另一轮。
- 仅询问页面检查项且未交接时，读设计依据后，Claude Code 用 Read 打开当前应用 AGENTS.md 核对专项摘记原文，再核对依赖。回答注明采用的专项约束或缺项。已有匹配摘记时就此列出检查项，限项目内读取。Claude Code 只用 Read，不查其他目录。
- 其他未交接任务加载主技能后直接读应用 DESIGN.md 或真实主题入口（Claude Code 用 Read，不先列目录），核对实装、锁文件和路由组件。读取匹配专项正文，复用本轮 stack.json 的 guides，排除 excluded_routes。
- 修改后或用户要求实拍时，在授权预览渲染，默认检查手机 390×884、平板 768×1024、桌面 1280×1024。只读审阅已有材料时不重拍。优先按 report.json 的 items、issues 和对应原图核对，修好本次问题再复验。
- 校验图与项目配色无关。先单独用原生看图工具读取指定校验图。无法看清、只见占位符或 Unsupported Image 时，本轮停止读图，明确“未目视”。直接按本轮测量和清单交接，不得从源码、主题、调色板、其他技能或图片解析中寻找答案。能看图才逐张核对原图，按文件名记录观察。禁止上传、扩大权限或重试被拒的路径。
<!-- ui-design-system:end -->
