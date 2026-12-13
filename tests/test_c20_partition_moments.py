"""Check partition moments by centered sums and exhaustive artificial examples.

All tables enumerated below are invented. No historical folds are inferred.
"""

from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest

from tools.c20_partition_moments import CERT, NOTE, PINS, ROOT, build_record, partition_moments, recover_squares


def centered_variance(m, n, wins, row_squares, column_squares, folds):
    """Use row, column and interaction terms of two centered matrices.

    Under separate row/column permutations the three terms are uncorrelated.
    The interaction contribution is the product of the two squared residual
    norms divided by the dimension of the doubly centered subspace.
    """
    k = len(folds)
    row_weight = sum(F(1, k * k * a) for a, _ in folds)
    col_weight = sum(F(1, k * k * b) for _, b in folds)
    cell_weight = sum(F(1, k * k * a * b) for a, b in folds)
    row_var = (row_squares - F(wins**2, m)) / ((m - 1) * n**2)
    col_var = (column_squares - F(wins**2, n)) / ((n - 1) * m**2)
    table_residual = wins - F(row_squares, n) - F(column_squares, m) + F(wins**2, m * n)
    weight_residual = cell_weight - row_weight / n - col_weight / m + F(1, m * n)
    return (row_var * (row_weight - F(1, m))
            + col_var * (col_weight - F(1, n))
            + table_residual * weight_residual / ((m - 1) * (n - 1)))


def enumerate_two_folds(widths, n, first_fold):
    """Row i beats exactly the first widths[i] columns in a toy ordering."""
    rows, columns = set(range(len(widths))), set(range(n))
    a, b = first_fold
    values = []
    for first_rows in combinations(rows, a):
        for first_cols in combinations(columns, b):
            second_rows = rows.difference(first_rows)
            second_cols = columns.difference(first_cols)
            scores = []
            for positive, negative in ((first_rows, first_cols), (second_rows, second_cols)):
                wins = sum(j < widths[i] for i in positive for j in negative)
                scores.append(F(wins, len(positive) * len(negative)))
            values.append(sum(scores) / 2)
    return values


class PartitionMoments(unittest.TestCase):
    def test_replay_and_shortest_row_upper_bound(self):
        script = ROOT / "tools/c20_partition_moments.py"
        record = (ROOT / "registries/c20-partition-moments.json").read_bytes()
        for flags in ([], ["-O"], ["-W", "error"]):
            output = subprocess.check_output([sys.executable, "-I", "-B", *flags, str(script)])
            self.assertEqual(output, record)
        example = json.loads(record)["issue_82_artificial_profile"]
        self.assertEqual(example["block_wins"], [170, 176, 170, 170, 170])
        self.assertEqual(F(example["maximum"]), 1 - F(6, 5*176))

    def test_a_changed_definition_or_comparison_requires_review(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for path in (*PINS, NOTE):
                (root/path).parent.mkdir(parents=True, exist_ok=True)
                (root/path).write_bytes((ROOT/path).read_bytes())
            self.assertEqual(build_record(root), build_record())
            original = (root/NOTE).read_text()
            (root/NOTE).write_text(original.replace("254,389", "251,635"))
            with self.assertRaises(ValueError):
                build_record(root)
            (root/NOTE).write_text(original)
            data = json.loads((root/CERT).read_bytes())
            data["delong_95"]["s10"]["numerator"] += 1
            (root/CERT).write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                build_record(root)

    def check_artificial(self, widths, n, first_fold):
        m = len(widths)
        a, b = first_fold
        columns = [sum(width > j for width in widths) for j in range(n)]
        inputs = (m, n, sum(widths), sum(x * x for x in widths),
                  sum(x * x for x in columns), (first_fold, (m - a, n - b)))
        values = enumerate_two_folds(widths, n, first_fold)
        mean = sum(values) / len(values)
        variance = sum((v - mean)**2 for v in values) / len(values)
        self.assertEqual(partition_moments(*inputs), (mean, variance))
        self.assertEqual(centered_variance(*inputs), variance)
        return inputs, values

    def test_unequal_folds_use_equal_weights_for_the_fold_means(self):
        inputs, values = self.check_artificial((0, 1, 3, 5), 5, (1, 3))
        self.assertEqual(len(values), 40)
        self.assertEqual(Counter(values), {F(i, 12): count for i, count in
                                          enumerate((1, 6, 7, 8, 6, 6, 4, 2), start=2)})
        self.assertEqual(partition_moments(*inputs), (F(9, 20), F(329, 14400)))

    def test_equal_folds_and_perfect_orderings(self):
        self.check_artificial((0, 2, 3, 4), 4, (2, 2))
        for width in (0, 4):
            with self.subTest(width=width):
                _, values = self.check_artificial((width,) * 4, 4, (2, 2))
                self.assertEqual(set(values), {F(width, 4)})

    def test_equal_moments_can_hide_different_rounding_tails(self):
        first, x = self.check_artificial((2, 2, 3, 5), 5, (2, 3))
        second, y = self.check_artificial((1, 3, 4, 4), 5, (2, 3))
        self.assertEqual(first, second)
        self.assertEqual(first[2:5], (12, 42, 38))
        self.assertEqual(partition_moments(*first), (F(3, 5), F(197, 28800)))
        self.assertEqual((len(x), len(y)), (60, 60))
        self.assertEqual([sum(v >= F(33, 40) for v in values) for values in (x, y)], [1, 0])
        rounded = [sum(F(33, 40) <= v < F(167, 200) for v in values) for values in (x, y)]
        self.assertEqual(rounded, [1, 0])
        self.assertEqual((max(x), max(y)), (F(5, 6), F(3, 4)))

    def test_recover_from_exact_placement_variances(self):
        self.assertEqual(recover_squares(4, 5, 9, F(59, 300), F(7, 160)), (35, 19))
        self.assertEqual(recover_squares(5, 4, 9, F(7, 160), F(59, 300)), (19, 35))
        # The unbiased placement variances are the certificate's aggregates.
        result = recover_squares(52, 83, 3491, F(299313, 6089876), F(184233, 4600856))
        self.assertEqual(result, (251635, 155711))
        self.assertTrue(all(type(value) is int for value in result))
        self.assertNotEqual(result, (254389, 154183))

    def test_centered_formula_for_each_stratified_margin_pairing(self):
        for matching_large_folds in (0, 1, 2):
            t = matching_large_folds
            folds = ((11, 17),) * t + ((11, 16),) * (2 - t)
            folds += ((10, 17),) * (3 - t) + ((10, 16),) * t
            for r, c in ((251635, 155711), (254389, 154183)):
                with self.subTest(large_pairs=t, squares=(r, c)):
                    args = (52, 83, 3491, r, c, folds)
                    mean, variance = partition_moments(*args)
                    self.assertIsInstance(mean, F)
                    self.assertIsInstance(variance, F)
                    self.assertEqual(mean, F(3491, 4316))
                    self.assertEqual(variance, centered_variance(*args))
                    if t == 0 and r == 251635:
                        self.assertEqual(variance, F(8074160673, 121396806159200))

    def test_bad_counts_or_margins_fail_closed(self):
        valid = (4, 5, 9, 35, 19, ((1, 3), (3, 2)))
        for index, bad in ((0, 4.0), (1, 0), (2, True), (2, 21), (2, -1),
                           (3, F(71, 2)), (3, 200), (4, 0), (5, ()),
                           (5, ((0, 3), (4, 2))), (5, ((1, 3), (3, 3))),
                           (5, ((1, 3), (3,))), (5, ((True, 3), (3, 2)))):
            with self.subTest(index=index, value=bad), self.assertRaises(ValueError):
                partition_moments(*valid[:index], bad, *valid[index + 1:])

    def test_nonintegral_recovered_squares_are_never_rounded(self):
        step = F(1, 10**12)
        row_var, col_var = F(59, 300), F(7, 160)
        for s10, s01 in ((row_var + step, col_var), (row_var, col_var - step),
                         (F(-1, 10), col_var), (True, col_var)):
            with self.subTest(s10=s10, s01=s01), self.assertRaises(ValueError):
                recover_squares(4, 5, 9, s10, s01)
