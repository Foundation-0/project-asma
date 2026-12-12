"""Independent exact checks on four invented readouts, using the CLI only."""

from fractions import Fraction as F
from itertools import combinations, product
import json
from pathlib import Path
import subprocess
import sys
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "tools" / "readout_feasibility.py"
REGISTRY = SCRIPT.parents[1] / "registries" / "readout-feasibility.json"
P = (F(1, 20), F(1, 10), F(1, 5), F(2, 5))
T = tuple(p / (1 - p) for p in P)
Z = (F(32, 51), F(23, 32), F(5, 6), F(43, 46))


def determinant_range(e):
    """A multi-affine polynomial on a box lies between its vertex extrema."""
    values = []
    for signs in product((-1, 1), repeat=4):
        a, b, c, d = (z + sign * e for z, sign in zip(Z, signs))
        # Clear the 9/7 cross-ratio. No data-dependent division is needed.
        values.append(9 * (d - a) * (c - b) - 7 * (c - a) * (d - b))
    return min(values), max(values)


def run_cli(*flags):
    return subprocess.run(
        [sys.executable, "-I", "-B", *flags, str(SCRIPT)],
        check=True, capture_output=True, timeout=20,
    ).stdout


class ReadoutFeasibilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output = run_cli()
        cls.record = json.loads(cls.output)

    def test_isolated_optimized_and_warning_strict_replay(self):
        self.assertEqual(self.output, REGISTRY.read_bytes())
        for flags in (("-O",), ("-W", "error")):
            with self.subTest(flags=flags):
                self.assertEqual(run_cli(*flags), self.output)

    def test_centres_are_the_full_varying_selection_vector(self):
        # Start with one low weight and t high weights. Move half the low
        # weight to high after applying the mixture-specific selection rule.
        high = tuple((6 + 10 * p) * t + F(1, 2) for p, t in zip(P, T))
        self.assertEqual(tuple(h / (h + F(1, 2)) for h in high), Z)
        self.assertEqual(self.record["inputs"], list(map(str, P)))
        self.assertEqual(self.record["centres"], list(map(str, Z)))

    def test_offset_lower_bound_excludes_every_projective_fit(self):
        row = self.record["offset"]
        lower, upper = F(row["lower"]), F(row["upper"])
        self.assertEqual((lower, upper), (F(1586417, 10**9), F(1586418, 10**9)))
        self.assertGreater(determinant_range(lower)[0], 0)
        lo, hi = determinant_range(upper)
        self.assertLess(lo, 0)
        self.assertGreater(hi, 0)

    def endpoint_bound(self, e, i, j, k):
        # For x=p/(1-p), write y=(a+m*x)/(1+r*x), where m/r is the
        # upper endpoint U. Clear positive denominators. Lower, upper,
        # lower boxes on a triple give these linear bounds on (a,m,r).
        x, y, w = T[i], T[j], T[k]
        low, high, last = Z[i] - e, Z[j] + e, Z[k] - e
        rows = (
            (-1, -x, low * x, -low),
            (1, y, -high * y, high),
            (-1, -w, last * w, -last),
        )
        # Cancel a and the RHS with nonnegative multipliers. For any cap
        # U <= 1+s, adding (-m_coeff) copies of m-(1+s)*r <= 0 leaves
        # (r_coeff + m_coeff*(1+s))*r <= 0. Since r>0 this bounds s below.
        weight = (last - high) / (last - low)
        weights = (weight, 1, 1 - weight)
        self.assertGreaterEqual(min(weights), 0)
        a_coeff, m_coeff, r_coeff, rhs = (
            sum(v * scale for v, scale in zip(column, weights)) for column in zip(*rows)
        )
        self.assertEqual((a_coeff, rhs), (0, 0))
        self.assertLess(m_coeff, 0)
        return r_coeff / (-m_coeff) - 1

    def test_physical_lower_bound_by_linear_elimination(self):
        row = self.record["physical"]
        lower, upper = F(row["lower"]), F(row["upper"])
        self.assertEqual((lower, upper), (F(8499241, 10**9), F(8499242, 10**9)))
        self.assertGreater(self.endpoint_bound(lower, 0, 1, 3), 0)

    def check_witness(self, row, bound):
        values = [row["witness"][key] for key in ("r", "c", "bias")]
        r, c, bias = map(F, values)
        self.assertEqual(values, list(map(str, (r, c, bias))))
        self.assertGreater(r, 0)
        self.assertTrue(0 <= c < 1)
        self.assertLessEqual(abs(bias), F(1, 20))
        readings = tuple(1 + bias - (1 - c) / (1 + r * t) for t in T)
        self.assertTrue(all(0 <= v <= 1 for v in readings))
        residuals = tuple(v - z for v, z in zip(readings, Z))
        self.assertEqual(row["witness"]["residuals"], list(map(str, residuals)))
        distance = max(map(abs, residuals))
        self.assertLessEqual(distance, bound)
        return readings, distance, bias

    def witness(self, family):
        row = self.record[family]
        readings, distance, bias = self.check_witness(row, F(row["upper"]))
        if family == "physical":
            self.assertEqual(bias, 0)
        self.assertGreater(distance, F(row["lower"]))
        return readings, distance

    def test_endpoint_tradeoff_by_nonnegative_linear_combinations(self):
        rows = self.record["endpoint_calibration"]
        self.assertEqual([row["epsilon"] for row in rows],
                         ["1/625", "1/500", "1/250", "1/125", "1/60"])
        for row in rows:
            e = F(row["epsilon"])
            with self.subTest(e=e):
                bounds = [self.endpoint_bound(e, *ijk) for ijk in combinations(range(4), 3)]
                least = max(F(0), *bounds)
                self.assertEqual(row["minimum_endpoint_excess"], str(least))
                _, _, bias = self.check_witness(row, e)
                self.assertEqual(bias, least)

    def test_whole_vector_witnesses_and_the_intermediate_error(self):
        _, offset = self.witness("offset")
        _, physical = self.witness("physical")
        self.assertLess(offset, F(1, 500))
        self.assertGreater(self.endpoint_bound(F(1, 500), 0, 1, 3), 0)
        self.assertLess(physical, F(1, 60))

    def test_two_sided_boxes_touch_at_half_the_witness_distance(self):
        # Midpoints provide a simultaneous collision, including the closed
        # boundary. A smaller radius fails for the most distant coordinate.
        for family in ("physical", "offset"):
            readings, distance = self.witness(family)
            midpoint = tuple((v + z) / 2 for v, z in zip(readings, Z))
            for centre in (Z, readings):
                self.assertEqual(max(abs(v - y) for v, y in zip(centre, midpoint)), distance / 2)
            i = max(range(4), key=lambda j: abs(readings[j] - Z[j]))
            lower, upper = sorted((readings[i], Z[i]))
            self.assertEqual(lower + distance / 2, upper - distance / 2)
            smaller = distance / 2 - F(1, 10**12)
            self.assertLess(lower + smaller, upper - smaller)
