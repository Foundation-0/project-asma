"""Unit and adversarial negative-control tests for formal synthesis (P01-P03 & Scan 23848)."""

from __future__ import annotations

import copy
from fractions import Fraction
import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import analyze_formal_synthesis as afs  # noqa: E402


class TestFormalSynthesisAndScan23848(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.report = afs.build_report()

    def test_01_p01_canonical_suffix_non_existence_and_disjoint_scan23848_partition(self) -> None:
        p01 = self.report["p01_scan23848_deconvolution"]
        self.assertEqual(p01["peak_count"], 173)
        self.assertEqual(p01["p01_canonical_suffix_count"], 0)
        self.assertEqual(len(p01["cdr2l_cleaved_bonds"]), 10)
        self.assertEqual(p01["cdr2l_uncleaved_bonds"], [1, 4, 13, 14])
        part = p01["disjoint_partition"]
        self.assertEqual(
            {name: values["peaks"] for name, values in part.items()},
            {
                "cdr2l_primary_by": 12,
                "cdr2l_aux_immonium": 8,
                "chimeric_615_026_ladder": 19,
                "unassigned_background": 134,
            },
        )
        self.assertGreater(
            part["chimeric_615_026_ladder"]["ion_current_pct"],
            part["cdr2l_primary_by"]["ion_current_pct"],
        )

    def test_01b_independent_partition_reconstructs_exact_disjoint_peak_sets(self) -> None:
        verify_script = ROOT / "results/formal-synthesis-2026-11-13/verify.py"
        spec = importlib.util.spec_from_file_location("formal_synthesis_partition_verify", verify_script)
        self.assertIsNotNone(spec)
        assert spec is not None and spec.loader is not None
        bundle_verify = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(bundle_verify)

        peaks = bundle_verify.load_selected_spectrum_peaks()
        partition = bundle_verify.reconstruct_p01_partition(peaks)
        self.assertEqual(len(peaks), 173)
        self.assertEqual(
            {name: len(indices) for name, indices in partition.items()},
            {
                "cdr2l_primary_by": 12,
                "cdr2l_aux_immonium": 8,
                "chimeric_615_026_ladder": 19,
                "unassigned_background": 134,
            },
        )
        items = list(partition.items())
        for index, (left_name, left) in enumerate(items):
            for right_name, right in items[index + 1:]:
                self.assertFalse(left & right, f"{left_name} overlaps {right_name}")
        self.assertEqual(set().union(*partition.values()), set(range(173)))

        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(AssertionError, "Missing spectrum registry"):
                bundle_verify.load_selected_spectrum_peaks(Path(tmp) / "missing.json")

    def test_01c_spectrum_registry_pin_is_mandatory_and_digest_checked(self) -> None:
        verify_script = ROOT / "results/formal-synthesis-2026-11-13/verify.py"
        spec = importlib.util.spec_from_file_location("formal_synthesis_pin_verify", verify_script)
        self.assertIsNotNone(spec)
        assert spec is not None and spec.loader is not None
        bundle_verify = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(bundle_verify)

        lines = bundle_verify.SUMS_PATH.read_text(encoding="utf-8").splitlines()
        with tempfile.TemporaryDirectory() as tmp:
            unpinned = Path(tmp) / "SHA256SUMS"
            unpinned.write_text(
                "\n".join(
                    line for line in lines
                    if not line.endswith(f"  {bundle_verify.SPECTRUM_REL}")
                ) + "\n",
                encoding="utf-8",
            )
            with mock.patch.object(bundle_verify, "SUMS_PATH", unpinned):
                with self.assertRaisesRegex(AssertionError, "does not pin the spectrum registry"):
                    bundle_verify.check_sha256sums()

        with mock.patch.object(bundle_verify, "SPECTRUM_SHA256", "0" * 64):
            with self.assertRaisesRegex(AssertionError, "not the pinned digest"):
                bundle_verify.check_sha256sums()

    def test_02_p02_permutation_unbiasedness_and_c20_witness(self) -> None:
        p02 = self.report["p02_c20_fold_vs_pooled_auc"]
        self.assertEqual(p02["pooled_auc_exact"], "3491/4316")
        self.assertEqual(p02["permutation_expected_fold_mean_exact"], "3491/4316")
        self.assertEqual(p02["witness_tied_pairs"], 0)
        self.assertEqual(p02["witness_pooled_concordant_pairs"], 3491)
        self.assertEqual(p02["witness_fold_mean_rounded_2dp"], "0.83")

    def test_03_p03_dual_checker_identities_and_reversal_boundary(self) -> None:
        p03 = self.report["p03_treatment_sequence_identities"]
        self.assertTrue(p03["dual_checker_distinct_alpha_skeleton"])
        self.assertEqual(p03["parameter_tuples_dual_verified"], 3375)
        self.assertEqual(p03["reference_90_10_resistant_fraction"], "10/19")

    def test_04_ast_auditor_rejects_float_division_and_alpha_renamed_tautology(self) -> None:
        with self.assertRaises(ValueError):
            afs.alpha_skeleton_sha256("def eval_regimes(x, y):\n    return x / y\n")
        skel_a = afs.alpha_skeleton_sha256("def f(a, b):\n    return a + b\n")
        skel_b = afs.alpha_skeleton_sha256("def g(u, v):\n    return u + v\n")
        self.assertEqual(skel_a, skel_b)

    def test_05_independent_bundle_verifier_passes_and_rejects_tampered_witness(self) -> None:
        verify_script = ROOT / "results/formal-synthesis-2026-11-13/verify.py"
        completed = subprocess.run(
            [sys.executable, str(verify_script)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)

        # Negative control: tie injection into C20 witness must be caught by independent verifier
        spec = importlib.util.spec_from_file_location("formal_synthesis_verify", verify_script)
        self.assertIsNotNone(spec)
        assert spec is not None and spec.loader is not None
        bundle_verify = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(bundle_verify)

        tampered = copy.deepcopy(self.report)
        tampered["p02_c20_fold_vs_pooled_auc"]["witness_folds"][0]["positives_num_1e6"][0] = (
            tampered["p02_c20_fold_vs_pooled_auc"]["witness_folds"][0]["negatives_num_1e6"][0]
        )
        with self.assertRaises(AssertionError):
            bundle_verify.check_p02_witness_independent(tampered)

        # Negative control: a sum-preserving partition-count tamper must fail.
        tampered_partition = copy.deepcopy(self.report)
        partition = tampered_partition["p01_scan23848_deconvolution"]["disjoint_partition"]
        partition["cdr2l_primary_by"]["peaks"] = 11
        partition["unassigned_background"]["peaks"] = 135
        with self.assertRaisesRegex(AssertionError, "Reported cdr2l_primary_by cardinality"):
            bundle_verify.check_p01_independent_dp(tampered_partition)

        # Boundary check on P03 exact inequality: at equality tau_2 == g * min(T0, tau_1), after_R == before_R (not <)
        s0, r0 = Fraction(90), Fraction(10)
        a, b = Fraction(1, 10), Fraction(1)
        tau1 = Fraction(10)
        g = (a * s0 + b * r0) / (s0 + r0)  # 19/100
        tau2_eq = g * min(s0 + r0, tau1)   # 19/10
        spec_ns: dict[str, object] = {}
        exec(afs.SPEC_SEQUENCE_CHECKER, spec_ns)
        before, after, _, _ = spec_ns["eval_regimes"](
            (90, 1), (10, 1), (1, 10), (1, 1), (10, 1), (tau2_eq.numerator, tau2_eq.denominator)
        )
        self.assertEqual(Fraction(*after[1]), Fraction(*before[1]))


if __name__ == "__main__":
    unittest.main()
