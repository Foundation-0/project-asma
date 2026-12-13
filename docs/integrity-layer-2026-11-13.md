# Integrity layer, 2026-11-13

This note records an offline bookkeeping layer for the public claims ledger. It is not scientific review, not clinical validation, and not a substitute for rerunning network audits on study sources.

## Components

1. **Claims ledger export** — `tools/export_claims_ledger.py` writes `registries/claims-ledger.json` with one record per labelled claim (identifier, label, statement, cited source ids, re-check commands, linked certificate paths, canonical SHA-256). `python3 tools/export_claims_ledger.py --check` fails when the committed export is stale.
2. **SHA-256 manifests** — `tools/check_sha256_manifests.py` replays every `SHA256SUMS` under `results/` and recomputes digest-bound `certificate_sha256` fields in registry JSON.
3. **Checker audit** — `tools/audit_checkers.py` selects the first offline command for each VERIFIED claim. It runs each selected command once and reuses its result across claims. It also probes eligible digest-bound certificates for tamper sensitivity. The frozen report is `results/integrity-audit-2026-11-13/audit.json`. Run `results/integrity-audit-2026-11-13/verify.py` to replay it.

The `checker` field identifies a recognized script in the command that ran.
The `recheck_commands` list retains later commands for reference. For example,
V45 and V46 share the result of `tools/analyze_soko_weft_discriminators.py --check`.
The audit gives no evidence that their separately listed verifier ran.
For a recursive self-check or the full test suite, the audit flags the skip,
records `run_executed: false` and `run_exit_zero: null`, and leaves `checker`
empty. It never substitutes a later command.

## V37 and V38 offline replay

`tools/audit_cdr2l_source_psm.py --check` and `tools/audit_cdr2l_spectrum_locator.py --check` verify committed certificates against pinned producing-code `implementation_sha256` (and the current tool hash where it differs), identification match fields, and MGF byte pins without `--live` network retrieval.

## Audit coverage (52 VERIFIED rows)

- **36** rows name at least one offline re-check command (`runs_offline: true`).
- **35** of those first commands replay with exit 0 inside the audit; **V02** (`python3 -m unittest discover -s tests -v`) is listed under `skipped_heavy_recheck` and is not executed in the audit (CI still runs the full suite). V53 checks fixed-score partitions and V54 checks readout feasibility. V50 is classified through its offline unittest command even though it has no standalone checker path.
- **16** rows have no offline checker (`no_offline_checker` in the audit summary):
  - **Doc-only (no command):** V03, V04, V05, V20, V21, V24, V27, V35.
  - **Network-only (commands filtered):** V08, V10, V11, V12, V13, V14, V15, V16.
- **`tamper_misses`** counts digest-bound certificates where a tamper probe did not fail (target 0). This is not the same as lacking an offline checker.

## Limits

- Network metadata audits are not replayed in this layer.
- Tamper probes cover certificates with `certificate_sha256` or a string `implementation_sha256` on digest-bound tools only.

Prepared with AI assistance (Cursor cloud agent, Composer 2.5) under human direction.
