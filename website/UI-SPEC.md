# UI spec: centring and spectral attribute removal

## Audience and job
A researcher in fair representation learning, or an admissions reader with an NLP background, who wants to know in under a minute what the paper showed, what we checked, and whether the check holds. The page's one job: show that centred SAL with k = 1 lands on the same TPR-gap as the released SAL with k = 2, and let the reader open one ratio and see the numbers behind that.

## Direction
- Product: an independent check of one result from Shao, Ziser and Cohen (EACL 2023), with a bench to inspect each ratio.
- Character: exact, level, unhurried.
- World: a lab bench with a tolerance gauge. The research object is a projection that removes a direction, and the extension's verdict is an interval falling inside a tolerance band. The page borrows the look of a gauge sheet: grey-green paper, one ochre tolerance colour.
- Moment: the equivalence band chart. It is the only place the accent fills an area.
- Signature: the shaded plus or minus 0.03 strip. It appears in the chart and, small, beside the verdict on the bench.

## Type pairing
Cochin for headings (weight 400, sizes from a 1.25 scale), Optima for text, Menlo for figures in the bench and chart labels with tabular numbers. All three ship with macOS; fallbacks are Georgia, the system sans and ui-monospace. No web fonts, so nothing blocks first paint.

## Palette and contrast
Declared in palette.json and checked with `prt contrast` (all pairs pass). Light: page #f3f4f1, panel #ffffff, text #20241f, muted #4f554d, accent #7a681e for the band edge with #6b5b14 for accent text. Dark: page #171a17, panel #212521, text #e6e8e2, muted #aab0a6, accent #d2bd62. The band fill is the accent at low opacity; every line on top of it is text colour.

## Spacing
4px grid. Page edge 24 (phone 16), panel padding 24, gap inside a group 8 to 12, between sections 48. Reading measure capped at 68ch.

## Layout archetype
Projection-bench split. First screen: left column holds the question, the verdict with its denominator, the control result and one action (open the bench); right column holds the equivalence chart. Below: the bench (one application view), then disclosures for the paper, our extension, methods and limits, evidence, sources and licences. Under 900px the split stacks with the chart second.

## Signature visualisation
Equivalence band chart, inline SVG drawn from data.json: x axis is the difference in TPR-gap from minus 0.04 to plus 0.04, the band covers minus 0.03 to plus 0.03, one row per ratio with the 90 percent interval as a line and the mean as a short vertical tick. The selected ratio's row is drawn heavier. A visually hidden table carries the same numbers.

## Control states
Ratio picker is a radio group (44px targets): idle, hover (surface step), focus (2px accent outline, 2px offset), checked (accent text and a filled marker). Buttons: idle, hover, focus, active (1px press), disabled while playback runs for the export. Loading, error with Retry, and empty states come from the starter.

## Motion
One user-started walk through the four ratios, 1.2 seconds per step, four steps, pausable, stops on a hidden tab. Under reduced motion the play control is hidden and the bench shows ratio 0.8 at once. No other animation.

## Copy tone
Plain statements with denominators. Each heading names its own setting (which ratio, which run, paper or ours). No exclamation marks, no hype, sentence case.

## References and the decision each informed
1. Unslop signs list (Damir Sokolovsky, CC BY 4.0): one accent used once per screen, no uppercase tracked labels, weights 400 and 500 only.
2. The paper's Table 2 layout: methods as columns and ratios as rows, so the bench uses the same order the paper uses.
3. Equivalence testing plots (two one-sided tests drawn as an interval against a margin): the chart form.
4. Engineering tolerance gauges: the band colour and the single shaded strip as the signature.
