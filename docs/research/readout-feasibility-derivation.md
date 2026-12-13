# How much calibration error can hide the change in selection?

This is a written mathematical argument for four invented readings. The
numerical checks bracket two roots and test feasible and infeasible cases.
The argument below establishes attainment at the roots and the tradeoff
between them. It makes no claim about the precision of a real assay.

## One fixed vector, two readout assumptions

Use the [cross-ratio study's changing-selection example](../../studies/expedition-mobius-ropt/README.md).
Write `x=p/(1-p)` and `q=(c+r x)/(1+r x)`. With `r(p)=6+10p` and
`c=1/2`, the four inputs and their exact outputs are

```text
p = (1/20, 1/10, 1/5, 2/5)
x = (1/19, 1/9,  1/4, 2/3)
Y = (32/51, 23/32, 5/6, 43/46).
```

Can a *single* pair `r>0, 0≤c<1` fit all four values within absolute error
`e` each? Minimize `max_i |z(x_i)−Y_i|` over the competing responses.
The [earlier measurement design](compartment-measurement-design.md) allowed
an unknown common additive offset. Here we compare that assumption with a
readout constrained to be a probability over the entire input range.

- A probability channel gives `z=α+(1−α−β)q`, with false-positive and
  false-negative fractions `α,β≥0` and `α+β<1`. Its upper endpoint is
  `U=1−β≤1`.
- A raw additive channel gives `z=q+b`, with `|b|≤1/20`. Its upper
  endpoint is `U=1+b`. All four fitted readings must lie in `[0,1]`.
  They are used without clipping. A positive offset can put the extrapolated
  endpoint above one.

Both have the form `z=(A+U r x)/(1+r x)` with `A<U`. The endpoint at
`p=1` is the limit as `x` tends to infinity. Only finite x enter the fit.
Constant or decreasing responses cannot meet even the first and last error
boxes for `e≤1/60`, since `Y₄−Y₁>2/60`. This also disposes of a channel
with zero or reversed contrast, and of complete conversion.

## A lower bound from the whole curve

Allow an upper endpoint `U≤1+t`, with `t≥0`. For the probability channel
take `t=0`. For the raw channel we can ask for the smallest offset allowance
`t≤1/20` that works. The same bounds hold if a probability channel is
followed by an additive offset of magnitude at most t.

The transformation

```text
G(x) = 1/(1+t−z(x)) = (1+r x)/(1+t−A+(1+t−U)r x)
```

is increasing and concave. Its derivative is `r(U−A)` divided by the
square of the positive denominator, which is nondecreasing. It is a line
when `U=1+t`. All four error boxes are disjoint and inside `(0,1)` for
`0≤e≤1/60`, so inversion gives closed intervals

```text
L_i = 1/(1+t−Y_i+e) ≤ G(x_i) ≤ 1/(1+t−Y_i−e) = H_i.
```

For each triple `i<j<k`, let `w=(x_k−x_j)/(x_k−x_i)`.
Concavity requires `H_j ≥ w L_i + (1−w)L_k`. Multiplying by the three
positive denominators and scaling by a positive constant gives

```text
P_ijk(e,t) = a e² + b e + c₀ + (a e + d)t ≥ 0.
```

| Triple | w | a | b | c₀ | d |
| --- | ---: | ---: | ---: | ---: | ---: |
| 123 | 19/27 | 58752 | 14266 | −57 | 890 |
| 124 | 19/21 | 450432 | 56530 | −513 | 13970 |
| 134 | 19/28 | 12512 | 2722 | −19 | 670 |
| 234 | 3/4 | 35328 | 5282 | −27 | 1070 |

In particular a probability channel requires `P_124(e,0)≥0`. Its positive
root `e₁` lies strictly between `0.008499241` and `0.008499242`. The other
three polynomials at `t=0` are already positive at the lower bracket.
All four increase in e for `e≥0`.

## A second lower bound survives a shared offset

Every competing response preserves the cross-ratio, since each difference
`z_j−z_i` equals `r(U−A)(x_j−x_i)/[(1+r x_i)(1+r x_j)]`. Thus

```text
C(z) = (z₃−z₁)(z₄−z₂)/[(z₄−z₁)(z₃−z₂)] = C(x) = 9/7.
```

On strictly ordered boxes, the partial derivatives of C have signs
`(−,+,−,+)`, as follows by differentiating its logarithm. Its maximum
therefore occurs at `z=Y+(−e,+e,−e,+e)`. At that corner,
`C(z)≥9/7` reduces to

```text
225216 e² + 21705 e − 35 ≥ 0.
```

The positive root `e₀` lies strictly between `0.001586417` and
`0.001586418`. Below it even the raw channel fails.

## Attainment and the complete tradeoff

For `e₀≤e≤e₁` define the least allowable endpoint excess by

```text
t_min(e) = max(0, max over the four triples of −P_ijk(e,0)/(a e+d)).
```

Necessity follows from the four concavity inequalities. To show sufficiency,
first set `e=e₀` and `t₀=−P_123(e₀,0)/(58752 e₀+890)`. Substitution of
the rational bracket for e₀ gives `0.03480<t₀<0.03481`. At the maximizing
corner above, the transformed values for the first three inputs are
`L₁,H₂,L₃`. They lie on one line by `P_123(e₀,t₀)=0`. The fourth
transformed value `H₄` lies on that same line. Indeed the reciprocal
transformation preserves the cross-ratio by cancellation, and fixing the
first three distinct values and C determines the fourth uniquely. This gives
a line through all four intervals, so all four necessary inequalities hold
and `t_min(e₀)=t₀`.

Now increase e to any point through e₁ and take `t=t_min(e)`. Because the
inequalities become weaker as e increases, `0≤t≤t₀`. For *a line* through
any three intervals, the middle value must meet both bounds from linear
interpolation. The second bound is `L_j ≤ w H_i+(1−w)H_k`, equivalently
`P_ijk(−e,t)≤0`. It held for the line at `(e₀,t₀)` and still holds at
`(e,t₀)` by nesting of the error intervals. Decreasing t preserves it
because `d−a e>0` for every row through e₁. The first bound holds by
construction. Together they suffice for each triple, since the interpolated
middle values fill the entire interval between the two extreme chords.

There is therefore a single line `G=l+m x` through all four intervals.
Here is a short justification. Each constraint `L_i≤l+m x_i≤H_i` is a
convex strip in the plane of line coefficients. Choose four points, each in
the three strips other than its own. The points are affinely dependent, so
some nonzero vector of weights sums to zero and gives weighted sum zero.
Separating positive from negative weights and normalizing yields the same
convex combination on both sides. For each strip at least one side uses
only points in that strip, so the common point belongs to all four.

The ordered intervals imply `m>0`. Also

```text
l = (38 G(x₁)−3 G(x₄))/35
  ≥ [38/(19/51+0.035+0.0085) − 3/(3/46−0.0085)]/35 > 1.
```

Hence `r=m/l>0`, `c=1−1/l∈(0,1)` and `b=t` give
`q+b=1+t−1/(l+m x)` in every box. These are admissible raw-channel
parameters. At e₁, `t_min=0`, so the same construction uses a perfect
probability channel with `α=β=0`. The two lower bounds are thus sharp,
including equality. For larger e the e₁ fit still works.

For example, at `e=1/500` the active triple is 123 and the least endpoint
excess is `882281/31484500`, about 0.02802. A raw response with this offset
can fit. A readout independently constrained to a smaller endpoint excess
cannot. These calculations condition on exact input fractions, shared
parameters and the stated form of the readout. Changing selection is only
one possible reason for a failed fit.

The thresholds measure distance to a **fixed** synthetic vector. If both
the vector and a competing response may move independently by the same
per-coordinate error, their closed boxes first touch at half that distance.
The triangle inequality proves necessity and coordinatewise midpoints
attain it. The older exercise of perturbing a different reference vector to
match a single cross-ratio has a different target.
