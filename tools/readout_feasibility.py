"""Exact checks on four artificial readouts. No data or fitted parameters."""

from fractions import Fraction as F
from itertools import combinations
import json


P = (F(1, 20), F(1, 10), F(1, 5), F(2, 5))
X = tuple(p / (1-p) for p in P)


def q(p, r, c):
    return (r*p + c*(1-p)) / (r*p + 1-p)


Z = tuple(q(p, 6+10*p, F(1, 2)) for p in P)


def secant_slack(e, indices, extra=F(0)):
    """Most favorable reciprocal-gap concavity slack under an endpoint cap."""
    i, j, k = indices
    u = 1 + extra
    left, middle, right = 1/(u-Z[i]+e), 1/(u-Z[j]-e), 1/(u-Z[k]+e)
    return middle - ((X[k]-X[j])*left + (X[j]-X[i])*right) / (X[k]-X[i])


def projective_slack(e):
    """Maximum possible cross-ratio minus the invariant for ordered boxes."""
    a, b, c, d = (z + sign*e for z, sign in zip(Z, (-1, 1, -1, 1)))
    if not a < b < c < d:
        raise ValueError("ordered-box argument does not apply")
    return (c-a)*(d-b)/((d-a)*(c-b)) - F(9, 7)


def bracket(slack):
    """Locate the first feasible side of a monotone test to one billionth."""
    scale = 10**9
    lo, hi = 0, 10**7
    while hi - lo > 1:
        mid = (lo+hi)//2
        if slack(F(mid, scale)) < 0:
            lo = mid
        else:
            hi = mid
    lower, upper = F(lo, scale), F(hi, scale)
    if not slack(lower) < 0 <= slack(upper):
        raise ArithmeticError("missing sign change")
    return lower, upper


def physical_fit(e):
    # The reciprocal-gap line through the two lower endpoints has beta=0.
    left, right = 1/(1-Z[0]+e), 1/(1-Z[3]+e)
    slope = (right-left)/(X[3]-X[0])
    intercept = left - slope*X[0]
    return slope/intercept, 1-1/intercept, F(0)


def offset_fit(e):
    # Interpolate the alternating first three contacts. Check the fourth below.
    a, b, c = Z[0]-e, Z[1]+e, Z[2]-e
    slope = (b-a)/(X[1]-X[0])
    ratio = slope*(X[2]-X[1])/(c-b)
    r = (ratio-1)/(X[2]-ratio*X[0])
    intercept = a - slope*X[0]*(1+r*X[1])
    upper = a + slope*(1/r+X[1])
    return r, intercept-upper+1, upper-1


def witness(params, error, cap):
    r, conversion, bias = params
    if not (r > 0 and 0 <= conversion < 1 and abs(bias) <= cap):
        raise ArithmeticError("inadmissible constant curve")
    readings = [q(p, r, conversion) + bias for p in P]
    residuals = [y-z for y, z in zip(readings, Z)]
    if not (min(readings) >= 0 and max(readings) <= 1
            and max(map(abs, residuals)) <= error):
        raise ArithmeticError("witness misses a readout band")
    return {"r": str(r), "c": str(conversion), "bias": str(bias),
            "residuals": list(map(str, residuals))}


def calibration_at(e):
    """At a prescribed e, solve each triple's affine cap inequality.

    Cross-multiply the positive denominators. The terms quadratic in the
    endpoint allowance cancel. Two evaluations recover the affine function.
    A common curve attaining the largest necessary allowance proves sufficiency.
    """
    required = {}
    for i, j, k in combinations(range(4), 3):
        def cleared(t):
            u = 1+t
            return (secant_slack(e, (i, j, k), t)
                    * (u-Z[i]+e)*(u-Z[j]-e)*(u-Z[k]+e))
        slope = cleared(F(1)) - cleared(F(0))
        if slope <= 0:
            raise ArithmeticError("unexpected cap coefficient")
        required[(i, j, k)] = -cleared(F(0))/slope
    cap = max(F(0), *required.values())
    if cap > F(1, 20):
        raise ArithmeticError("required allowance outside the model")
    # Intersect all slope intervals for lines through the transformed bands.
    lower = [1/(1+cap-z+e) for z in Z]
    upper = [1/(1+cap-z-e) for z in Z]
    slope = max((lower[j]-upper[i])/(X[j]-X[i]) for i, j in combinations(range(4), 2))
    intercept = max(y-slope*x for x, y in zip(X, lower))
    params = slope/intercept, 1-1/intercept, cap
    return {"epsilon": str(e), "minimum_endpoint_excess": str(cap),
            "witness": witness(params, e, cap)}


def build_record():
    result = {"scope": "invented_fixed_four_vector_absolute_error",
              "inputs": list(map(str, P)), "centres": list(map(str, Z))}
    for name, slack, fit, cap in (
            ("physical", lambda e: secant_slack(e, (0, 1, 3)), physical_fit, F(0)),
            ("offset", projective_slack, offset_fit, F(1, 20))):
        lower, upper = bracket(slack)
        result[name] = {"lower": str(lower), "upper": str(upper),
                        "witness": witness(fit(upper), upper, cap)}
    result["endpoint_calibration"] = [
        calibration_at(e) for e in (F(1, 625), F(1, 500), F(1, 250), F(1, 125), F(1, 60))]
    return result


if __name__ == "__main__":
    print(json.dumps(build_record(), indent=2, sort_keys=True))
