# Feature Design Anti-patterns

## Drawing before defining behavior

**Failure:** Jump directly from a feature name to KPI cards, tables, and buttons.

**Correction:** Define actors, actions, states, permissions, evidence, and acceptance first.

## Invented product authority

**Failure:** Assume who may approve, override, delete, or run automation because the page needs an action.

**Correction:** Mark missing authority as `needs-decision`.

## Status theater

**Failure:** Treat “Done”, “Approved”, or a progress percentage as proof.

**Correction:** Define the evidence that makes the claim trustworthy.

## Hidden recovery semantics

**Failure:** Specify only the happy path.

**Correction:** Include blocking, conflict, retry, resume, rollback, cancellation, and human takeover where they change the experience.

## Feature design mutates IA

**Failure:** Reorganize menus or page hierarchy while specifying a feature.

**Correction:** Preserve approved IA and hand navigation changes to `ui-design-nav`.

## Proposal presented as fact

**Failure:** Fill missing business rules with plausible defaults.

**Correction:** Keep `confirmed`, `proposed`, and `needs-decision` distinct.

## 中文复核示例

- 容易误判的做法是看到功能名便开始排版。
- 先列用户、权限、可执行动作和不可用时的提示。
- 用可以改期与无可用时段两种输入检查页面反馈和下一步。缺少输入时标记待复核，不用相邻页面的结果代替。
