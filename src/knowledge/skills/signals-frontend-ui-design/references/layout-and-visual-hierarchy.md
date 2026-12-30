# Layout and visual hierarchy

Identify the main task and the evidence needed to choose the next action. Start from the approved page shell and comparable screen. Use the shared dimensions, spacing, control styles and theme roles. Explain any intentional difference.

## Specify the composition

1. Locate the title, current context, primary action and supporting actions. Keep actions close to their scope. Avoid presenting a row action as a page action.
2. Group information by task. Use the existing type hierarchy, spacing and alignment to separate groups. Choose density by reading and comparison needs. Keep essential warnings and recovery visible.
3. Describe reflow at the host's actual breakpoints. State what wraps, stacks, moves into disclosure or scrolls. Preserve logical reading order, keyboard reachability and selection when resizing.
4. Check long translations, text enlargement, narrow landscape, sticky regions and the on-screen keyboard. Include loading, empty, error and permission-limited layouts where they change the structure.

## Example of a responsive report

| Region | Wide layout | Narrow layout |
|---|---|---|
| Header | Report title and period aligned with the shared page actions | Keep title and period visible. Wrap actions below in the same reading order. |
| Filters | Existing toolbar above the results | Keep the applied count and reset reachable. Return focus to the filter trigger after closing the panel. |
| Summary | Align comparable figures to the grid | Stack by decision priority. Preserve units, labels and comparison period. |
| Detail | Shared table with aligned numeric columns | Keep identity and essential comparison values accessible. Put supporting detail behind a labeled control when appropriate. |

For dashboards and charts, identify the question, unit, scale, time range, freshness and comparison baseline. Distinguish zero from unavailable data. Use the approved data palette with labels, symbols or patterns and a readable equivalent for values. Provide keyboard and touch alternatives to hover details. Define whether a filter changes one panel or the whole dashboard. Keep healthy panels usable when a separate panel fails.
