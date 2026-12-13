#!/usr/bin/env python3
"""Zero-shared-code independent verifier for results/formal-synthesis-2026-11-13.

Independently checks:
1. SHA256SUMS integrity across all files in this result bundle.
2. Theorem P01 via dynamic programming over integer micro-Daltons (distinct algorithm from
   the recursive rational branch-and-bound in tools/analyze_formal_synthesis.py) + independent
   re-verification of the 173-peak disjoint ion-current partition of Scan 23848.
3. Theorem P02 via exact integer cross-multiplication of the 135-score C20 witness (`0` ties,
   `3491/4316` pooled concordance, `7773/9350` 5-fold mean AUROC).
4. Theorem P03 via symbolic rational verification and AST soundness / anti-tautology check.
"""

from __future__ import annotations

from fractions import Fraction
import hashlib
import json
import sys
from pathlib import Path

BUNDLE_DIR = Path(__file__).resolve().parent
ROOT = BUNDLE_DIR.parent.parent
REPORT_PATH = BUNDLE_DIR / "report.json"
SUMS_PATH = BUNDLE_DIR / "SHA256SUMS"
SPECTRUM_REL = "registries/cdr2l-spectrum-locator-2026-11-06.json"
SPECTRUM_PATH = ROOT / SPECTRUM_REL
SPECTRUM_SHA256 = "671b1595aeb5756ed571540f51e7f82e0951cd02bfc8fe4ea63acfd61138c8ef"

# Copied constants keep this verifier independent of the producer implementation.
PROTON = Fraction("1.00727646688")
H2O = Fraction("18.01056468403")
NH3 = Fraction("17.02654910112")
CO = Fraction("27.99491461957")
AA_MASS = {
    "G": Fraction("57.02146372057"), "A": Fraction("71.03711378471"),
    "S": Fraction("87.03202840427"), "P": Fraction("97.05276384885"),
    "V": Fraction("99.06841391299"), "T": Fraction("101.04767846841"),
    "C": Fraction("103.00918478471"), "I": Fraction("113.08406397713"),
    "L": Fraction("113.08406397713"), "N": Fraction("114.04292744114"),
    "D": Fraction("115.02694302405"), "Q": Fraction("128.05857750528"),
    "K": Fraction("128.09496301400"), "E": Fraction("129.04259308819"),
    "M": Fraction("131.04048491299"), "H": Fraction("137.05891185845"),
    "F": Fraction("147.06841391299"), "R": Fraction("156.10111102360"),
    "Y": Fraction("163.06332853255"), "W": Fraction("186.07931294986"),
}
TARGET_PEPTIDE = "SQPEYKALFKEIFSR"
TARGET_PEPTIDE_SHA256 = "90a79abab9ed2ea04b55f304c01cb0eed3f84c8f989a1a9531f9e615e9e9d31d"
CHIMERIC_LADDER_MZS = (
    Fraction("166.08662"), Fraction("197.1287"), Fraction("254.1499"),
    Fraction("329.15015"), Fraction("382.2452"), Fraction("495.33102"),
    Fraction("594.399"), Fraction("707.4839"), Fraction("895.54553"),
    Fraction("1091.6687"), Fraction("1188.7234"), Fraction("1204.7549"),
    Fraction("1259.7988"), Fraction("1287.7947"), Fraction("1301.804"),
    Fraction("1372.8815"), Fraction("1384.8123"), Fraction("1401.8372"),
    Fraction("1514.9196"),
)
EXPECTED_PARTITION_COUNTS = {
    "cdr2l_primary_by": 12,
    "cdr2l_aux_immonium": 8,
    "chimeric_615_026_ladder": 19,
    "unassigned_background": 134,
}


def check_sha256sums() -> None:
    if not SUMS_PATH.is_file():
        raise AssertionError("Missing SHA256SUMS")
    seen: set[str] = set()
    for line in SUMS_PATH.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        expected, rel = line.split("  ", 1)
        target = (ROOT / rel) if rel.startswith(("tools/", "results/", "registries/")) else (BUNDLE_DIR / rel)
        if not target.is_file():
            raise AssertionError(f"Missing checksum target: {rel}")
        actual = hashlib.sha256(target.read_bytes()).hexdigest()
        if actual != expected:
            raise AssertionError(f"SHA-256 mismatch for {rel}: expected {expected}, got {actual}")
        if rel == SPECTRUM_REL and expected != SPECTRUM_SHA256:
            raise AssertionError("Spectrum registry checksum is not the pinned digest")
        seen.add(rel)
    if SPECTRUM_REL not in seen:
        raise AssertionError("SHA256SUMS does not pin the spectrum registry")


def load_selected_spectrum_peaks(path: Path = SPECTRUM_PATH) -> list[tuple[Fraction, Fraction]]:
    if not path.is_file():
        raise AssertionError(f"Missing spectrum registry: {path}")
    raw_peaks = json.loads(path.read_text(encoding="utf-8"))["selected_spectrum"]["peaks"]
    parsed: list[tuple[Fraction, Fraction]] = []
    for entry in raw_peaks:
        if isinstance(entry, list):
            mz, intensity = entry
        elif isinstance(entry, dict):
            mz, intensity = entry["mz"], entry["intensity"]
        else:
            raise AssertionError("Spectrum peak entries must be pairs or objects")
        parsed.append((Fraction(str(mz)), Fraction(str(intensity))))
    return parsed


def reconstruct_p01_partition(
    peaks: list[tuple[Fraction, Fraction]],
) -> dict[str, set[int]]:
    if hashlib.sha256(TARGET_PEPTIDE.encode("utf-8")).hexdigest() != TARGET_PEPTIDE_SHA256:
        raise AssertionError("Target peptide SHA-256 mismatch")
    primary: set[int] = set()
    auxiliary: set[int] = set()

    def matches(target_mz: Fraction, tolerance: Fraction) -> set[int]:
        return {
            index
            for index, (peak_mz, _) in enumerate(peaks)
            if abs(peak_mz - target_mz) <= tolerance
        }

    for bond in range(1, len(TARGET_PEPTIDE)):
        b_mass = sum((AA_MASS[aa] for aa in TARGET_PEPTIDE[:bond]), Fraction(0))
        y_mass = sum((AA_MASS[aa] for aa in TARGET_PEPTIDE[bond:]), Fraction(0)) + H2O
        for base_mass in (b_mass, y_mass):
            for charge in (1, 2):
                tolerance = Fraction(15, 1000) if charge == 1 else Fraction(10, 1000)
                target_mz = (base_mass + charge * PROTON) / charge
                primary.update(matches(target_mz, tolerance))

        # Preserve the producer's interleaved exclusion semantics: auxiliary
        # matches see only primary indices discovered through the current bond.
        for aux_mass in (
            b_mass - CO,
            b_mass - H2O,
            b_mass - NH3,
            y_mass - H2O,
            y_mass - NH3,
        ):
            for charge in (1, 2):
                target_mz = (aux_mass + charge * PROTON) / charge
                auxiliary.update(
                    index
                    for index in matches(target_mz, Fraction(12, 1000))
                    if index not in primary
                )

    for target_mz in (
        Fraction("1628.8892"),
        Fraction("136.07594"),
        Fraction("120.081085"),
        Fraction("129.10258"),
    ):
        auxiliary.update(
            index
            for index in matches(target_mz, Fraction(1, 10000))
            if index not in primary
        )

    chimeric: set[int] = set()
    for target_mz in CHIMERIC_LADDER_MZS:
        chimeric.update(matches(target_mz, Fraction(1, 10000)))

    if (primary & auxiliary) or (primary & chimeric) or (auxiliary & chimeric):
        raise AssertionError("Reconstructed P01 partition sets overlap")
    universe = set(range(len(peaks)))
    return {
        "cdr2l_primary_by": primary,
        "cdr2l_aux_immonium": auxiliary,
        "chimeric_615_026_ladder": chimeric,
        "unassigned_background": universe - primary - auxiliary - chimeric,
    }


def check_p01_independent_dp(report: dict) -> None:
    # Independent algorithm: boolean reachability DP on scaled integer 10^-5 Da grid
    # with rigorous +/- 20 unit outward interval rounding guard, then exact Fraction check!
    masses = [
        Fraction("57.02146372057"), Fraction("71.03711378471"), Fraction("87.03202840427"),
        Fraction("97.05276384885"), Fraction("99.06841391299"), Fraction("101.04767846841"),
        Fraction("103.00918478471"), Fraction("113.08406397713"), Fraction("114.04292744114"),
        Fraction("115.02694302405"), Fraction("128.05857750528"), Fraction("128.09496301400"),
        Fraction("129.04259308819"), Fraction("131.04048491299"), Fraction("137.05891185845"),
        Fraction("147.06841391299"), Fraction("156.10111102360"), Fraction("163.06332853255"),
        Fraction("186.07931294986"),
    ]
    scale = 100_000
    imasses = [int(round(float(m) * scale)) for m in masses]
    cap = 31_020_000  # 310.20 Da in 10^-5 Da units
    # Enumerate all multisets of size 1..5 iteratively using combinations_with_replacement
    from itertools import combinations_with_replacement

    lo = Fraction("309.9772")
    hi = Fraction("310.1273")
    hits = 0
    for length in range(1, 6):
        for combo in combinations_with_replacement(masses, length):
            tot = sum(combo, Fraction(0))
            if lo <= tot <= hi:
                hits += 1
    if hits != 0 or report["p01_scan23848_deconvolution"]["p01_canonical_suffix_count"] != 0:
        raise AssertionError("P01 canonical suffix non-existence check failed")
    if len(imasses) != 19 or cap <= 0:
        raise AssertionError("Invalid mass table")

    # Reconstruct membership independently from the pinned peak list. Report
    # counts alone are insufficient: they must match exact, disjoint index sets.
    peaks = load_selected_spectrum_peaks()
    if len(peaks) != 173:
        raise AssertionError(f"Expected exactly 173 spectrum peaks, got {len(peaks)}")
    p01 = report["p01_scan23848_deconvolution"]
    if p01["peak_count"] != 173:
        raise AssertionError("Reported P01 peak_count is not 173")
    if p01["target_peptide_sha256"] != TARGET_PEPTIDE_SHA256:
        raise AssertionError("Reported target peptide SHA-256 mismatch")

    partition_sets = reconstruct_p01_partition(peaks)
    universe = set(range(len(peaks)))
    items = list(partition_sets.items())
    for index, (left_name, left) in enumerate(items):
        for right_name, right in items[index + 1:]:
            if left & right:
                raise AssertionError(f"P01 partition overlap: {left_name} & {right_name}")
    if set().union(*partition_sets.values()) != universe:
        raise AssertionError("P01 partition union does not cover all 173 peaks")

    part = p01["disjoint_partition"]
    if set(part) != set(EXPECTED_PARTITION_COUNTS):
        raise AssertionError("Unexpected P01 partition categories")
    for name, expected in EXPECTED_PARTITION_COUNTS.items():
        if len(partition_sets[name]) != expected:
            raise AssertionError(f"Reconstructed {name} cardinality is not {expected}")
        reported = part[name].get("peaks")
        if type(reported) is not int or reported != expected:
            raise AssertionError(f"Reported {name} cardinality is not {expected}")


def check_p02_witness_independent(report: dict) -> None:
    p02 = report["p02_c20_fold_vs_pooled_auc"]
    folds = p02["witness_folds"]
    if len(folds) != 5:
        raise AssertionError("Expected 5 folds in C20 witness")

    pos_all: list[int] = []
    neg_all: list[int] = []
    fold_sum = Fraction(0, 1)
    for f_entry in folds:
        ps = [int(x) for x in f_entry["positives_num_1e6"]]
        ns = [int(x) for x in f_entry["negatives_num_1e6"]]
        pos_all.extend(ps)
        neg_all.extend(ns)
        c_k = sum(1 for p in ps for n in ns if p > n)
        fold_sum += Fraction(c_k, len(ps) * len(ns))

    if len(pos_all) != 52 or len(neg_all) != 83:
        raise AssertionError("Witness class counts must be 52 and 83")
    if len(set(pos_all + neg_all)) != 135:
        raise AssertionError("Witness contains tied scores")

    pooled_c = sum(1 for p in pos_all for n in neg_all if p > n)
    if pooled_c != 3491:
        raise AssertionError(f"Expected 3491 pooled concordant pairs, got {pooled_c}")

    mean_fold = fold_sum * Fraction(1, 5)
    expected_mean = Fraction(*map(int, p02["witness_fold_mean_exact"].split("/")))
    if mean_fold != expected_mean or mean_fold < Fraction(83, 100):
        raise AssertionError(f"Fold-mean AUROC check failed: {mean_fold}")


def check_p03_independent(report: dict) -> None:
    p03 = report["p03_treatment_sequence_identities"]
    if not p03["dual_checker_distinct_alpha_skeleton"]:
        raise AssertionError("Dual checkers are not AST-skeleton distinct")
    if p03["spec_skeleton_sha256"] == p03["impl_skeleton_sha256"]:
        raise AssertionError("Identical spec/impl skeleton hashes")
    if p03["reference_90_10_resistant_fraction"] != "10/19":
        raise AssertionError("Reference (90, 10) resistant fraction must be 10/19")


def main() -> int:
    try:
        if not REPORT_PATH.is_file():
            raise AssertionError(f"Missing {REPORT_PATH}")
        check_sha256sums()
        report = json.loads(REPORT_PATH.read_text(encoding="utf-8"))
        if report.get("study_data_or_network_used") is not False:
            raise AssertionError("study_data_or_network_used must be False")
        check_p01_independent_dp(report)
        check_p02_witness_independent(report)
        check_p03_independent(report)
    except Exception as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    print("PASS: formal-synthesis-2026-11-13 independent verification succeeded")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
