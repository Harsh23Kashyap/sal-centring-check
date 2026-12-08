# Unslop review

Signs list: unslop by Damir Sokolovsky, CC BY 4.0, commit 620163e (references/signs.md). Screenshots looked at: 3 of the QA set (desktop home, tablet at 200% text, phone at 250% text).

## Direction
- Product: an independent check of one SAL result, with a bench to inspect each training ratio.
- Character: exact, level, unhurried.
- World: a lab bench with a tolerance gauge; grey-green paper and one ochre tolerance colour.
- Moment: the equivalence band chart.
- Signature: the shaded plus or minus 0.03 strip, in the chart and small on the bench.

## Audit by group
- Surfaces and colour: no gradients, glows, blobs or glass. One accent, used for the band, the selected ratio and the export button. Hairline borders at about 10% opacity.
- Type: headings at weight 400, body at 400, figures at 500 at most. No uppercase tracked labels, no italic emphasis. Numbers in one format per column, tabular figures in mono.
- Icons: none used; no emoji.
- Spacing: values on a 4px grid in rem; panels share one padding.
- Copy: no greeting, no exclamation marks, no hype words. Each heading names its setting (ratio, our run or the paper).
- Components: one chart, one series, the selected row heavier. No badges or pills.
- Hero: split layout, question and verdict on the left, chart on the right; one action.
- Motion: one user-started walk through 4 ratios; hidden under reduced motion; pauses on a hidden tab.

## Found and fixed
- A visible "Saved results loaded" status line sat between the kicker and the headline after load: chrome with no information. Fixed: the live region is emptied once the data loads (it still announces loading and errors).
- The first QA run found layout shift (CLS 0.94 mobile, 0.81 desktop), a hidden table overflowing at 200% and 250% text, and the bench heading squeezed at 250% on a phone. Fixed: the page content renders before the data arrives, with reserved space for the chart and bench; the hidden table was removed (the same numbers sit in the visible table under Our extension); smaller h1 and h2 on narrow screens. The rerun passed 39 of 39 checks.

## Left as is
- The chart's tick labels are SVG text, so they do not grow with enlarged text. The same values are in the table under Our extension.
- On desktop the right column is empty below the chart; the split keeps the verdict and the chart side by side on the first screen.
- The phone screenshot at 250% text is 16,240 px tall and could only be read at a reduced scale; the QA narrow-column and overflow checks passed on it.
