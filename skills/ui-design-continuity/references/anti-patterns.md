# UI Continuity Anti-patterns

## Rebuilding the product around each page

**Failure:** Every new page gets a new sidebar, header, or tab hierarchy.

**Fix:** Partition the approved baseline and replace only page-local regions.

## Freezing everything

**Failure:** “Keep the shell” is interpreted as every text value and DOM byte being immutable.

**Fix:** Preserve structure and identity while allowing contract-defined active states and live data.

## Positive feedback becomes blanket approval

**Failure:** “This is better” promotes all visible labels, values, and interactions to product truth.

**Fix:** Record the approved scope explicitly.

## Local feedback triggers global redesign

**Failure:** Correct one navigation issue by deleting or reorganizing unrelated approved elements.

**Fix:** Use the scoped feedback patch.

## Latest screenshot wins

**Failure:** A newer generated image overrides an approved specification.

**Fix:** Resolve authority by artifact type; surface conflicts between approved sources.

## Rendered equals accepted

**Failure:** Successful generation is reported as final approval.

**Fix:** Keep candidate, preferred, approved visual master, and approved product contract as separate maturity states.

## 中文复核示例

- 容易误判的做法是把保持一致理解成冻结所有文字和数据。
- 保持已批准的导航结构和组件标识，允许当前选中项与实时内容随页面变化。
- 切换两个页面，分别核对共用区域、页面特有内容和返回时的选中状态。缺少输入时标记待复核，不用相邻页面的结果代替。
