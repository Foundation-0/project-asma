"""Exact, fixed-score stratified partition moments from pinned aggregates only."""

import argparse
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CERT = "results/auroc-provenance-20261113/certificate.json"
NOTE = "docs/c20-fold-free-partition-audit-2026-11-13.md"
RECORD = ROOT / "registries/c20-partition-moments.json"
PINS = {
    CERT: "ae5e22751c455c9f365e367643d8df37c1b907a8fa5a3442277b83035e5bbe44",
    "results/auroc-provenance-20261113/arithmetic.py":
        "dfaca04e7765e8bd96565d2b2864fac18957ec36ce5a0595afd3103663887f13",
}


def validate_counts(m, n, wins):
    if (any(type(x) is not int for x in (m, n, wins))
            or min(m, n) < 2 or not 0 <= wins <= m*n):
        raise ValueError("need two nontrivial classes and an integer win count")


def validate_squares(m, n, wins, rows, columns):
    """Necessary checks only. No reconstruction or general feasibility claim."""
    validate_counts(m, n, wins)
    for count, width, squared in ((m, n, rows), (n, m, columns)):
        if (type(squared) is not int or (squared - wins) % 2
                or squared * count < wins**2 or not wins <= squared <= wins * width):
            raise ValueError("impossible squared count")
    if rows + columns > wins**2 + wins or rows*m + columns*n > m*n*wins + wins**2:
        raise ValueError("impossible cell count or negative interaction norm")


def recover_squares(m, n, wins, s10, s01):
    """Invert the two unbiased sample variances for a tie-free win table."""
    validate_counts(m, n, wins)
    if any(type(s) is not F or s < 0 for s in (s10, s01)):
        raise ValueError("need exact nonnegative placement variances")
    rows = (m-1)*n**2*s10 + F(wins**2, m)
    columns = (n-1)*m**2*s01 + F(wins**2, n)
    if rows.denominator != 1 or columns.denominator != 1:
        raise ValueError("nonintegral tie-free squared count")
    result = rows.numerator, columns.numerator
    validate_squares(m, n, wins, *result)
    return result


def partition_moments(m, n, wins, row_squares, column_squares, folds):
    """Uniform independent permutations of each class, fixed fold margins.

    Return mean and population variance of the equally weighted fold AUROCs.
    Group ordered pairs of wins by whether row and column indices coincide.
    """
    validate_squares(m, n, wins, row_squares, column_squares)
    if (not isinstance(folds, (tuple, list)) or not folds
            or any(not isinstance(pair, (tuple, list)) or len(pair) != 2
                   or any(type(x) is not int or x < 1 for x in pair) for pair in folds)
            or tuple(map(sum, zip(*folds))) != (m, n)):
        raise ValueError("folds must partition both classes with positive margins")
    k = len(folds)
    same = row_only = col_only = F(0)
    neither = F(k * (k-1))  # distinct folds for the two winning cells
    for a, b in folds:
        unit = F(1, a*b)
        same += unit
        row_only += unit * (b-1)
        col_only += unit * (a-1)
        neither += unit * (a-1) * (b-1)
    second = (wins * same
              + (row_squares - wins) * row_only / (n-1)
              + (column_squares - wins) * col_only / (m-1)
              + (wins**2 - row_squares - column_squares + wins)
              * neither / ((m-1)*(n-1))) / (k*k*m*n)
    mean = F(wins, m*n)
    variance = second - mean**2
    if not 0 <= variance <= mean * (1-mean):
        raise ValueError("inconsistent partition moments")
    return mean, variance


def toy_rounding(widths):
    """Enumerate labelled splits by choosing the first fold's two rows and three columns."""
    values = []
    for rows in combinations(range(4), 2):
        for cols in combinations(range(5), 3):
            score = F(0)
            for i, width in enumerate(widths):
                for j in range(width):
                    if (i in rows) == (j in cols):
                        score += F(1, 12 if i in rows else 8)
            values.append(score)
    return {"widths": list(widths), "partitions": len(values),
            "rounds_to_printed_value": sum(F(33, 40) <= x < F(167, 200) for x in values)}


def synthetic_maximum():
    """Check the calibrated Ferrers example in issue 82, comment 6850429857."""
    # Public artificial row widths, unrelated to any individual's data.
    widths = (10, 17, 23, 28, 33, 37, 40, 43, 46, 49, 51, 54, 56, 58, 60,
              62, 64, 65, 67, 68, 69, 71, 72, 73, 74, 75, 76, 77, 78, 79,
              80, 80, 81, 82, 82) + (83,)*17
    columns = [sum(w > j for w in widths) for j in range(83)]
    moments = (sum(widths), sum(w*w for w in widths), sum(h*h for h in columns))
    if moments != (3491, 254389, 154183):
        raise ValueError("issue example does not match the comparison")
    folds = ((11, 16),)*2 + ((10, 17),)*3
    start_row = start_col = 0
    wins = []
    for a, b in folds:
        wins.append(sum(min(b, max(0, width-start_col))
                        for width in widths[start_row:start_row+a]))
        start_row += a
        start_col += b
    attained = sum(F(w, a*b) for w, (a, b) in zip(wins, folds)) / len(folds)
    # No fold has fewer than 16 columns. The shortest row wins only 10.
    losses = min(b for _, b in folds) - min(widths)
    ceiling = 1 - F(losses, len(folds)*max(a*b for a, b in folds))
    if attained != ceiling or (start_row, start_col) != (len(widths), len(columns)):
        raise ValueError("construction and universal loss bound disagree")
    return {"source_comment": 6850429857, "block_wins": wins,
            "necessary_losses": losses, "maximum": str(attained)}


def build_record(root=ROOT):
    for path, pin in PINS.items():
        if sha256((root / path).read_bytes()).hexdigest() != pin:
            raise ValueError(f"frozen source changed: {path}")
    source = json.loads((root / CERT).read_bytes())
    cohort, components = source["cohort"], source["delong_95"]
    m, n, wins = cohort["refractory"], cohort["sensitive"], cohort["concordant"]
    if cohort["tied"] or (m, n) != (components["positive_n"], components["negative_n"]):
        raise ValueError("incompatible cohort or ties")

    def component(key):
        obj = components[key]
        return F(obj["numerator"], obj["denominator"])

    squares = recover_squares(m, n, wins, component("s10"), component("s01"))
    # The note is historical prose. Bind its exact input clause, not unrelated edits.
    clause = "`sum_r = 3,491`, `sum_r2 = 254,389`, `sum_c2 = 154,183`"
    if (root / NOTE).read_text(encoding="utf-8").count(clause) != 1 or wins != 3491:
        raise ValueError("review the recorded comparison before changing its inputs")
    challenger = (254389, 154183)
    cases = []
    for t in range(3):
        folds = ((11, 17),)*t + ((11, 16),)*(2-t) + ((10, 17),)*(3-t) + ((10, 16),)*t
        mean, var = partition_moments(m, n, wins, *squares, folds)
        _, alternate = partition_moments(m, n, wins, *challenger, folds)
        cases.append({"within_fold_pairs": sum(a*b for a, b in folds),
                      "folds": folds, "mean": str(mean), "variance": str(var),
                      "variance_if_reported_moments_apply": str(alternate)})
    return {"version": 1, "scope": "fixed_scores_uniform_stratified_partitions_only",
            "source_sha256": PINS, "comparison_note": NOTE, "comparison_clause": clause,
            "classes": [m, n], "wins": wins, "squared_sums_from_certificate": squares,
            "squared_sums_reported": challenger, "same_squared_sums": squares == challenger,
            "cases": cases, "issue_82_artificial_profile": synthetic_maximum(),
            "artificial_rounding_examples": [
                toy_rounding((2, 2, 3, 5)), toy_rounding((1, 3, 4, 4))]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="require byte-identical replay")
    args = parser.parse_args()
    rendered = json.dumps(build_record(), sort_keys=True, indent=2) + "\n"
    if args.check:
        if RECORD.read_bytes() != rendered.encode("utf-8"):
            parser.exit(1, "C20 partition record differs from exact replay\n")
        print("PASS: fixed-score partition moments and artificial rounding examples")
    else:
        print(rendered, end="")


if __name__ == "__main__":
    main()
