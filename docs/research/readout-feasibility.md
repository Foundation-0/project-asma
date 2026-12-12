# When can measurement bias hide a change in selection?

**12 December 2026 · V54 · VERIFIED on synthetic inputs · N0 · not externally reviewed**

A change in the way cells are selected can give four readings that no single
constant selection rule can match exactly. How much measurement error would
let a constant rule explain **all four**? In this invented example the answer
depends strongly on what the instrument can report at the top of its range.

| Competing readout | Smallest maximum absolute error needed for a fit |
| --- | ---: |
| A probability across the entire input range, including unknown false positives and false negatives | About **0.850 percentage points** |
| A raw signal with one common additive offset of up to five percentage points | About **0.159 percentage points** |

These are thresholds for a mathematical example. They say nothing about the
actual error of an assay or which mechanism operates in a patient.

## A measurement that changes the answer

Imagine a scale that reads slightly high. All four samples can look reasonable
on that scale, even if it would read above 100% on a pure high-state input.
A probability readout cannot do that. The distinction becomes testable if
the response at that endpoint can be constrained independently.

At a residual error of 0.2 percentage points per reading, a constant rule can
match the four readings only if its extrapolated upper endpoint is allowed
to exceed 100% by at least **2.8023 percentage points** (rounded). A smaller
allowance rules out the whole competing family at that precision. At equality
an explicit constant curve fits. This provides a question to ask of a proposed
measurement system before interpreting any change in a ratio.

The table gives other points on the same boundary. Both columns use percentage
points of the readout. The endpoint excess is a property of the underlying
readout curve before residual error. A noisy endpoint observation would need
its own uncertainty allowance.

| Permitted error at each of four readings | Minimum permitted excess above the upper endpoint |
| ---: | ---: |
| 0.16 | 3.4577 |
| 0.20 | 2.8023 |
| 0.40 | 1.7733 |
| 0.80 | 0.1817 |
| 1.6667 (exact fraction 1/60) | 0 |

## What was held fixed

The [earlier cross-ratio study](../../studies/expedition-mobius-ropt/README.md)
uses four starting fractions `p=(1/20,1/10,1/5,2/5)`. Its varying selection
rule `r(p)=6+10p` with conversion `c=1/2` generates the target readings
`(32/51,23/32,5/6,43/46)`. We take those exact values as the target and
allow every competing constant selection weight `r>0` and conversion
fraction `0≤c<1` to be refit. All four input fractions must be known exactly.
The same parameters must explain every reading.

The previous study asked how much the readings around **a fixed reference
curve** could move before one summary, the cross-ratio, matched that of the
varying rule. This follow-up asks for the distance from the **full target
vector** to any admissible constant curve. Its two new thresholds are
comparable to each other. Dividing either by the old study's scalar threshold
would combine different questions.

There is also a distinction between fitting a fixed target and deciding
whether two uncertain sets of predictions overlap. If both predictions may
move independently by the same error in each coordinate, their boxes first
touch at **half** the distances in the first table. The midpoint works for
both. No distribution or statistical confidence level is assumed.

## How a fit is ruled out, and how it is established

1. A ratio of differences cancels the common offset from a constant response.
   Even the most favorable arrangement of the four error intervals cannot
   match that ratio below an error of 0.001586417. An explicit constant curve
   with an offset fits by 0.001586418.
2. Requiring a probability imposes another restriction. On the input odds
   scale, the reciprocal of the gap to the upper bound must be concave.
   Readings 1, 2 and 4 already violate this condition below 0.008499241.
   At 0.008499242 an admissible curve fits all four, including reading 3.
3. The [derivation](readout-feasibility-derivation.md) proves the exact
   boundaries, attainment at equality and the tradeoff between them. It
   explains why testing every triple suffices for this particular family.
   The [replay record](../../registries/readout-feasibility.json) contains
   rational brackets, all residuals, and attainable curves at five error
   levels. Exact nonexistence arguments accompany the constructive fits.

At the earlier illustrative error of 1/60, **both** readout families can
explain the four readings. A failure of the fit at a smaller error would
challenge the joint model of state definition, constant parameters and
readout. It would not establish that selection is the changing process,
nor distinguish conversion from misclassification. Clipping, nonlinear
calibration, drift in the starting fractions or a different response family
would require a new calculation. The two upper bounds in this exercise
are assumptions to check against a proposed instrument.

## What transferred from the other projects

- [Weft PR #256](https://github.com/Moissanite-Labs/weft/pull/256) checks
  whether a recovered parameter lies in its allowed range. Here the
  analogous test is whether an excellent fit requires an impossible
  probability at an unmeasured input.
- [Proven Commons mission PR #37](https://github.com/Proven-Commons/mission/pull/37)
  warns about holding nuisance parameters fixed. Its example comes from
  Asma. This calculation lets the entire constant curve vary.
- [Foundation-0's causal certificate project](https://github.com/Foundation-0/causal-dag-certs/blob/80b15ce06623ff44c17f75b2b0f1fc6e1cb0a7cf/docs/iv.md#L32-L44)
  pairs universal bounds with constructions attaining them.
  [Quotient LP PR #12](https://github.com/Foundation-0/quotient-lp-bounds/pull/12)
  checks impossibility through nonnegative combinations of inequalities.
  Our separate tests eliminate the unknown coefficients this way.

The PRs above were open at inspection. The [source registry](../../registries/sources.json)
pins their actual revisions (S189–S192). All implementations here are
original. No upstream code was executed or copied.

## Offline replay

```sh
python3 -I -B tools/readout_feasibility.py > /tmp/asma-readout.json
cmp /tmp/asma-readout.json registries/readout-feasibility.json
python3 -m unittest tests.test_readout_feasibility -v
```

The [producer](../../tools/readout_feasibility.py) works in rational arithmetic.
The [tests](../../tests/test_readout_feasibility.py) use only its printed output.
They check all 16 corners of the four-dimensional box for the first lower
bound, eliminate coefficients independently for the second and for each
calibration point, and evaluate every proposed curve directly. They check
identical output in isolated, optimized and warnings-as-errors modes. The
continuous tradeoff is a written argument. Its finite checks cover the
listed points and root brackets. This work uses no study inputs or fitted
patient parameters.
