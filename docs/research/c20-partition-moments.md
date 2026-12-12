# How much can the five-fold average move when only the split changes?

**12 December 2026 · V53 · VERIFIED aggregate arithmetic · N0 · not externally reviewed**

For a fixed score ordering with the archived discovery aggregates, a uniformly
random stratified split into five groups of 27 gives a standard deviation of
**0.008155396** in the average of the five within-group AUROCs. This is
about 0.82 percentage points of variation from the split alone. It can be
calculated exactly without the scores or any historical fold labels.

The [November partition note](../c20-fold-free-partition-audit-2026-11-13.md)
also discusses a constructed example. Its pooled pair count matches the archive,
but its uncertainty differs. One of its reported extremes can be justified:
the largest possible five-fold average on that particular artificial example
is **437/440**. The two tables have different second moments. The example cannot supply
the maximum or simulation frequencies for the released ordering.

## Why the distinction matters

AUROC here counts how often a refractory case scores above a sensitive one.
The pooled value compares every cross-class pair. The fold mean compares only
pairs in the same fold and averages the five fractions equally. Two tables
can have exactly the same total wins while distributing them differently among
the rows and columns. That changes how much a random split can move the result.

[zero-aska already identified the calibration mismatch during review of
PR #98](https://github.com/Foundation-0/project-asma/pull/98#discussion_r4562480272).
The [public issue example by mithrax-exo](https://github.com/Foundation-0/project-asma/issues/82#issuecomment-6850429857)
gives the constructed row widths. This follow-up turns the observation into a
replayable comparison, calculates the partition variance and checks an extremum.
The source comment and review were read on 12 December. The quantities below
describe two separate objects.

| Quantity | Archived score aggregates | Constructed example from issue #82 |
| --- | ---: | ---: |
| Refractory × sensitive | 52 × 83 | 52 × 83 |
| Concordant pairs U | 3,491 | 3,491 |
| Sum of squared row wins R | 251,635 | 254,389 |
| Sum of squared column wins C | 155,711 | 154,183 |
| DeLong standard error | 0.03778395 | 0.03866963 |
| Split standard deviation, 862 within-fold pairs | 0.00815540 | 0.00811934 |

Those last two rows quantify different sources of variation. DeLong's
structural components describe sampling uncertainty in a discrimination
estimate. The split calculation below holds the entire ordering fixed.

The [archived certificate](../../results/auroc-provenance-20261113/certificate.json)
reports no cross-class ties. Write m=52, n=83 and let a win have value 1.
The [archived definition](../../results/auroc-provenance-20261113/arithmetic.py)
uses unbiased sample variances of row wins divided by n and column wins
divided by m. Invert those definitions directly.

```text
R = (m−1) n² S10 + U²/m       S10 = 299313/6089876
C = (n−1) m² S01 + U²/n       S01 = 184233/4600856
DeLong variance = S10/m + S01/n
```

Both sums are integers. Relabeling rows or columns leaves them unchanged.
A matrix with the second pair of sums cannot be a relabeling of the first.
This comparison assumes the archived aggregates and definitions. It does
not independently verify how the workbook was read.

## Exact variation from a random partition

Keep the scores fixed. Independently and uniformly permute each class into
labelled folds with positive, fixed sizes `(a_f,b_f)`. Use the **unweighted**
mean of K fold AUROCs. This is the same randomization as
[P02's expectation argument](../../results/formal-synthesis-2026-11-13/PROOF.md).
Its separate artificial example has different fold sizes.

Each winning cell contributes weight `1/(K a_f b_f)` if its two members
are in fold f, zero otherwise. Its expected weight is `1/(mn)`.
For the second moment expand the square as a sum over **ordered** pairs
of winning cells. Put `D=1/(K²mn)`. Each sum below runs over all folds.

| Relationship | Ordered count | Expected product divided by D |
| --- | ---: | --- |
| Same cell | U | Σ 1/(ab) |
| Same row only | R−U | Σ (b−1)/(ab) divided by (n−1) |
| Same column only | C−U | Σ (a−1)/(ab) divided by (m−1) |
| Different rows and columns | U²−R−C+U | [Σ (a−1)(b−1)/(ab) + K(K−1)] divided by (m−1)(n−1) |

For example, after assigning the first cell to a fold with margins a,b,
a different column in the same row joins it with probability
`(b−1)/(n−1)`. For two distinct rows and columns, the two cells can also
be in different folds. For each ordered pair of different folds the two
cell weights cancel their four size factors, giving the term `K(K−1)`.
Multiplying each count by its expected product, summing and subtracting
`(U/(mn))²` gives the population variance over partitions.

For two folds with 11 refractory and three with 10, and three folds
with 17 sensitive and two with 16, there are three size pairings up to
fold order. The equal-total-size case is the first row.

| Within-fold pairs | Folds of size (11,17) | Exact variance from archived aggregates | Standard deviation |
| ---: | ---: | ---: | ---: |
| 862 | 0 | 8074160673/121396806159200 | 0.008155396 |
| 863 | 1 | 80853571323/1213968061592000 | 0.008161049 |
| 864 | 2 | 20241383979/303492015398000 | 0.008166697 |

All three means are 3491/4316. The variance is conditional on the stated
uniform permutations. Fitting a model again changes the scores. Sampling
correlated splits, averaging predictions and then scoring, or selecting
folds based on ranks would each change the question.

## What can be recovered from the public example?

In the issue's constructed table, a row of width w beats columns 1 through w.
The shortest row wins only 10 comparisons. Its fold must contain at least
16 columns, so there are at least six losses. Every loss costs at least
`1/(5×176)` in the fold mean, since the largest fold pair count is 176.
This bounds the mean above by `1−6/880 = 437/440`.

Assign consecutive blocks of the sorted rows and columns to two (11,16)
folds followed by three (10,17) folds. The within-fold wins are
`170,176,170,170,170`. This attains the bound. The result covers the
unconstrained stratified maximum only. The earlier minimum, rank-balanced
extremes, simulation tails and Kruskal–Wallis results remain unverified.
The comment and merged note even specify different rank-balance tolerances
(2.5% versus 2%). No solver run or original simulation was reproduced here.

## Why the rounding frequency remains open

A one-sided threshold of 0.825 includes scores at or above 0.835. Half-up
rounding to the printed two-decimal value instead requires the interval
`[33/40,167/200)`. A reported exceedance frequency cannot stand in for
the probability of that interval. The simulation SD of 0.008106 is a
finite-sample report. Its difference from the exact SD alone would not
invalidate a simulation.

Two small invented win tables illustrate a stronger limit. Their sorted
widths are `(2,2,3,5)` and `(1,3,4,4)`, with five columns each. Both have
`U=12,R=42,C=38`. Split into (2,3) and (2,2). Over all 60 equally likely
labelled partitions, both means are 3/5 and both variances are 197/28800.
The first example hits the rounding interval once, the second never does.
Thus the moments do not determine a rounding frequency in general. This
example does not establish the range of possible tails at the study size.

For [issue #103](https://github.com/Foundation-0/project-asma/issues/103),
the exact fixed-score spread provides a calibration check for future split
simulations. A fold gap alone cannot diagnose a training or calibration
effect. Keep the actual margin pairing, score provenance, averaging rule
and rounding event explicit. The historical explanation C20 still needs
original fold and model provenance. No pilot execution or retention rule changes.

## Replay and provenance

```sh
python3 -I -B tools/c20_partition_moments.py --check
python3 -m unittest tests.test_c20_partition_moments -v
```

The [calculation](../../tools/c20_partition_moments.py) pins the archived
certificate and variance definitions by SHA-256. It checks the comparison
clause in the November note and reproduces the [aggregate record](../../registries/c20-partition-moments.json)
byte for byte. A second implementation in the tests uses centered row,
column and interaction terms. Exhaustive artificial partitions and a changed
source test check both the formula and the source boundary.

Method credit goes to the [Aletheia metric attribution check](https://github.com/Foundation-0/aletheia/blob/1be179e6b58eb0976ab236da5e11141b8b63fb6c/evidence/track-s20d-claim-to-witness-tomography/claim_witness_checker.py#L502-L529)
in open PR #152 and [Soko's objective-preserving control](https://github.com/ahrazzle/soko/blob/3cecb8373a8d06486b034bd1ba052d3db8cb75b1/tests/test_precision_must_fail_controls.py#L146-L160).
The comparison tests whether a result belongs to the claimed experiment and
which conclusions survive preserving a summary statistic. The original
implementation uses Python's standard library and public aggregates only.
No study files, score vectors, participant rows or upstream software were
acquired or run for this calculation. No claim of method novelty or clinical
performance follows.
