# Project Asma

> Named in honour of loving mother Asma Ansari who lost her life as a result of ovarian cancer. 


A small, evidence-led workspace working toward less suffering and loss from
ovarian cancer, in honour of Asma Ansari. The [purpose and measures of
success](docs/mission.md) define an **open-ended** research scope: any rigorous,
permitted contribution across histotypes — reproductions, open-data analyses,
methods, curated resources, and negative results — under the project's data and
claim-label rules.

**Website:** [foundation-0.github.io/project-asma](https://foundation-0.github.io/project-asma/)

**Research only.** This repository is not clinical advice, a diagnostic service,
or clinical decision support. Reproduction does not establish a new classifier,
clinical validity, or improved patient outcomes.

## Scope summary (2026-11-05)

| Layer | What it covers |
| --- | --- |
| **Mission** | Trustworthy ovarian cancer research outputs; no clinical decision support. |
| **Active track** | [Pilot 001](protocols/pilot-001.md) — primary platinum-refractory **HGSOC** signature reproduction (endpoint and gates unchanged). |
| **Frontier exploration** | [Research continuation record](docs/research-continuation.md) — anti-Yo antigen/presenter questions, synthetic identifiability checks, and broader team handoffs; no frontier study-data execution. |
| **Future tracks** | Ranked [candidate directions](docs/directions.md); each needs a protocol PR and owner Gate 0 before study-data execution. |

## Start here

| Read | Purpose |
| --- | --- |
| [Purpose and measures of success](docs/mission.md) | Open-ended mission, guardrails, and measures of progress |
| [Candidate research directions](docs/directions.md) | Ranked public-data directions and verification log |
| [Recruiting trial-landscape snapshot](docs/trial-landscape-2026-11-05.md) | **VERIFIED** aggregate phase/keyword audit of public registry text; no eligibility or clinical inference |
| [Interventional trial landscape, 2026-11-13 UTC](docs/trial-landscape-v2-2026-11-13.md) | **VERIFIED** all-status registration counts and a pinned keyword map; not efficacy or treatment guidance |
| [TCGA-OV cohort reconciliation, 2026-11-13 UTC](docs/tcga-ov-cohort-reconciliation-20261113.md) | **VERIFIED** catalog counts for 608 GDC cases and 489 cBioPortal samples; data availability only, not biology or clinical guidance |
| [Current ecosystem research fit](docs/ecosystem-research-fit-2026-11-12.md) | Source-pinned Soko / Proven Commons / Foundation-0 assessment, existing team dependencies and bounded proposed research tests |
| [Research preservation and continuation](docs/research-continuation.md) | Public-source handoffs, frontier hypotheses, rejected interpretations and executable synthetic checks |
| [Discovery round 2 — 2026-11-05](docs/discovery-round2-2026-11-05.md) | CDR2L HLA-II evidence, protein-function alternatives and independent tests of immune specificity and harm |
| [Research frontier — 2026-10-22](docs/frontier-2026-10-22.md) | Evidence, open questions, and limits |
| [Pilot protocol](protocols/pilot-001.md) | Proposed reproduction and robustness study |
| [Pilot feasibility audit](docs/pilot-001-feasibility-audit.md) | Source-checked inputs, methods, patient-independence questions, and execution blockers |
| [Input and linkage resolution — 2026-10-23](docs/pilot-001-input-resolution.md) | Executed metadata checks, recovered source locations, and remaining reproduction gaps |
| [Published-score verification specification](protocols/pilot-001-score-verification.md) | Fixed numerical check and recorded execution basis |
| [Discovery-score AUROC result](docs/pilot-001-score-verification-result.md) | Executed preliminary result, comparison failure and remaining provenance limits |
| [Discovery AUROC discrepancy analysis](docs/pilot-001-auc-discrepancy.md) | Candidate explanations (a)–(e) for 0.80885 vs printed 0.83; public scores only |
| [Discovery AUROC provenance, 2026-11-13](docs/auroc-provenance-20261113.md) | Where 0.83 and 0.80885 each come from; sheet recalculation with an interval; discrimination, not clinical utility |
| [Validation capacity](docs/pilot-001-validation-capacity.md) | Executed aggregate calculation of what the available cohort can establish at 98% specificity |
| [Exploratory subset plan](protocols/pilot-001-exploratory-subset-plan.md) | Pre-registered statistical contract for the 13/8 frozen subset: endpoints, permitted inputs, decision rules, uncertainty and stop rules fixed before any real-data number; not executed |
| [Held-out evaluation tools](docs/heldout-evaluation.md) | Original evaluation code tested on artificial cases, with patient separation and paired comparisons |
| [Independent progress](docs/pilot-001-independent-progress.md) | Matrix-header diagnostic, score lineage and concrete supplement-legend mismatch |
| [Exact variation from changing folds](docs/research/c20-partition-moments.md) | Fixed-score split variance, a separate constructed maximum, and what the two summaries leave unresolved |
| [When calibration hides a change in selection](docs/research/readout-feasibility.md) | Exact error thresholds for fitting four invented readings under two measurement models |
| [Preprocessing provenance](docs/pilot-001-preprocessing-provenance.md) | Located transformations, replicate-averaging example and unresolved execution history |
| [Public-input reconstruction contract](protocols/pilot-001-independent-reconstruction.md) | Prospective discovery-only requirements and stop rules |
| [Code-audit addendum — 2026-10-24](docs/pilot-001-code-audit-addendum.md) | Static code findings beyond the earlier audit, reconciled with it |
| [Reconstruction decisions](protocols/pilot-001-reconstruction-decisions.md) | Fixed input assembly, folds, model settings, aggregation and runtime target |
| [Synthetic pipeline validation](docs/pilot-001-synthetic-validation.md) | Executed fixture tests, complete model run and pinned runtime |
| [Source adapter and execution conditions](docs/pilot-001-source-adapter.md) | Verified-byte parsing, source-format fixtures and observed runtime controls |
| [Data-use disposition](docs/pilot-001-data-use.md) | Noncommercial research scope, source terms and remaining execution conditions |
| [Roadmap](docs/roadmap.md) | Small milestones and decision gates |
| [Barry Rosen research survey](docs/research/barry-rosen.md) / [bibliography](docs/research/barry-rosen-bibliography.md) | Public professional research assessment and candidate questions |
| [Registries](registries/README.md) | Structured sources and candidate data provenance |
| [Reproducibility and data protection](docs/reproducibility-and-data.md) | What may be collected, stored, and published |
| [Contributing](CONTRIBUTING.md) / [agent guidance](AGENTS.md) | Review and evidence standards |
| [Claims ledger](CLAIMS.md) | PROVEN / VERIFIED / KNOWN / CONJECTURE labels for public statements |
| [Compartment measurement design](docs/research/compartment-measurement-design.md) | Synthetic precision boundaries for distinguishing selection from substantial conversion; independent checker and assumption-failure controls |
| [Paper scaffold](paper/manuscript.md) | Working manuscript: question, pre-registered methods, Results not yet run |
| [Question](templates/research-question.md), [experiment](templates/experiment.md), [manifest](templates/provenance-manifest.md) templates | Reusable working records |

## Paper

Working manuscript source: [paper/manuscript.md](paper/manuscript.md) (scaffold only —
not peer reviewed, no invented results). Methods follow
[pilot 001](protocols/pilot-001.md). Claim labels: [CLAIMS.md](CLAIMS.md).
Citation metadata: [CITATION.cff](CITATION.cff) and [.zenodo.json](.zenodo.json)
(DOI badge after first Zenodo release).

## Current state

The **2026-11-04 software rerun** closes the stale source-adapter fixture and
current-runtime probe gaps. The rebuilt pinned environment passed 179 R
assertions and the full 100-repeat synthetic pipeline, 19 R bridge assertions
through the adapter, 30 adapter Python tests under pinned CPython, and all 40
technical execution checks. The current validation records' implementation
hashes match the tested files. See the [synthetic validation](docs/pilot-001-synthetic-validation.md#pinned-image-rerun-2026-11-04)
and [source-adapter report](docs/pilot-001-source-adapter.md). These are software
results on artificial inputs; no study files were acquired or fitted. Gate 0
owner decisions are recorded on 2026-11-05 ([roadmap](docs/roadmap.md#pilot-001--gate-0-owner-decisions-2026-11-05)):
study data on the owner's MacBook in **Ontario**; the shared cloud host (AWS us-east-1)
is for CI and artificial dry runs only. Condition **(a)** attestation is recorded
for **2026-11-05 only** ([#31](https://github.com/Foundation-0/project-asma/issues/31#issuecomment-6662220698)).
Before study-data fitting, macOS preflight **(b)**, aggregate-only handling **(c)**,
A2 option B and A3 implementation remain open. A [GitHub source recheck](docs/pilot-001-open-questions.md#github-follow-up-2026-11-04)
found no new upstream release resolving the missing inputs.

The **2026-10-29 [validation-capacity analysis](docs/pilot-001-validation-capacity.md)**
uses existing aggregate counts to quantify a study-design limit. Even a hypothetical
13 correct results out of 13 long-term-sensitive patients gives a one-sided
95% lower specificity bound of only **79.4%**. A lower bound of 98% requires at
least **149 independent sensitive patients with zero false positives**, under a
fixed test threshold and binomial sampling assumptions. This is a best-case
minimum, not a powered recruitment target. The candidate cohort's independence
remains unresolved; no new patient scores or model performance were evaluated.
The separate [evaluation library](docs/heldout-evaluation.md) prepares patient
checks, simple comparisons and uncertainty calculations using artificial tests.

The scaffold and static audit were followed by public-source investigation on
**2026-10-23**. PDC metadata and processed-file headers were inspected in memory;
the [resolution report](docs/pilot-001-input-resolution.md) separates measured
catalog overlap from the paper's prediction eligibility and missing analysis
inputs. Public supplemental materials were also inspected transiently. Only
reviewed aggregate results and source provenance are retained here.

The [published-score check](docs/pilot-001-score-verification-result.md) has now
run under the user's explicit instruction: discovery AUROC is **0.80885**
(half-up to two decimals is **0.81**), versus printed discovery **0.83**, with difference **0.02115** outside
the fixed 0.02 tolerance. Source files and exact joins passed validation; this
is a preliminary supplied-score discrepancy, not evidence of an original-paper
error or completed model reproduction. External scientific review is **deferred**
(Gate 0 Q4, 2026-11-05); label any new result **not externally reviewed**.

No full PDC abundance matrix was downloaded, no author analysis code was executed,
and no model was trained on study data. Missing input/method provenance still
prevents full reproduction. On 2026-10-25 the owner decided that the
consolidated [source request](templates/pilot-001-source-request.md) is
authorized **as a draft only**: the owner alone decides whether and when to send
it, from their own account. The owner subsequently sent it; see the canonical
[sending record](docs/pilot-001-source-request-handoff.md). Automated
sessions never post or send it, and the earlier automated posting attempts
should not have happened. The owner also confirmed that the recorded data
inspections and synthetic model runs were intended results of autonomous
research. Recruiting collaborators or reviewers remains on hold. Work continues from public sources
and internal checks; unresolved provenance and external-review questions remain
explicit.

A [code-audit addendum](docs/pilot-001-code-audit-addendum.md) (2026-10-24) adds
static findings, mostly beyond the earlier records. These cover which loaded
objects can feed the plotted cross-validation, label orientation and operating
points, the uncoded branches of panel selection, alignment details, and
package-version sensitivity.

Independent investigation recovered an author-released imputed discovery matrix
whose header exactly matches **all 168 response-labelled measurement rows and
all 135 published discovery-score sample keys**. This resolves the naming gap
for that candidate input. A complete-member audit now verifies its ZIP CRC and
finds **all 64 panel symbols exactly once among 8,800 feature rows**. Abundance
fields were discarded after hashing, without numerical analysis. Transformation
into the original model workspaces and later reuse conditions remain unresolved.

The direct PDC header route did not supply patient links. The code's discovery
score lineage is located, but its export to the released scores remains untraced.
A content mismatch also makes the available Figure S3 legend unsuitable for
authoritative figure-panel assignments. The [progress report](docs/pilot-001-independent-progress.md)
records the recovered input, these limitations and the reconstruction path.

On **2026-10-25**, the [decision record](protocols/pilot-001-reconstruction-decisions.md)
specifies a discovery-only reconstruction with explicit replicate averaging,
patient-stratified folds, seeds, model parameters and complete prediction checks.
Direct R/package releases are hash-pinned; the subsequent
[synthetic validation](docs/pilot-001-synthetic-validation.md) records the installed
dependency inventory and execution tests. The selected phase is independent
noncommercial research with no persistent patient-level files and no reuse of author analysis code. The
[data-use assessment](docs/pilot-001-data-use.md) separates those choices from
a conditional Canadian research-use basis and its remaining execution-context
checks. The current workspace is not yet verified for that research run.
The independently written pipeline has now been tested on artificial fixtures,
including all 100 repetitions using the three pinned model packages. No study-data
model fit or new clinical result is claimed. The frozen decision record remains
unchanged; its prospective runtime status is superseded by the validation report.

The [source adapter](docs/pilot-001-source-adapter.md) now validates pinned source
bytes, exact clinical membership and selected values before R assembly. Generated
XLSX/matrix fixtures passed the complete adapter-to-model path. The
2026-11-04 rerun verifies the adapter changes made after the 2026-10-27 run and
passes the current runtime's probe on a cgroup v2 host. Python parsing, private
transfer and R fitting share a pinned container with Docker logging disabled.
Live acquisition,
processing jurisdiction and hosting/use conditions remain unverified.
No study sources were ingested by the adapter. Those remaining conditions must
cover acquisition, parsing, transfer and fitting before research execution.
Live acquisition of study files, a real-source input check and fitting each need
the owner's Gate 0 sign-off on the MacBook in Canada with macOS preflight and
[data-use](docs/pilot-001-data-use.md) conditions ([roadmap](docs/roadmap.md#pilot-001--gate-0-owner-decisions-2026-11-05)).

The scope starts with HGSOC. Primary refractory disease (failure of initial
therapy) must be distinguished from later platinum-resistant recurrence. Other
histotypes require their own questions, labels, and study designs.

## Check the scaffold

Python 3.10+ and its standard library are sufficient, plus the `git` executable
in a Git checkout; no package installation or network access is needed:

```sh
python3 tools/validate.py
python3 -m unittest discover -s tests -v
python3 tools/check_implementation_hashes.py
```

In a Git checkout, ``check_implementation_hashes.py`` exits 0 when every registry
hash is current or an allowlisted stale revision. Without a matching git top level
(for example a GitHub/Zenodo source archive, or the same archive unpacked inside
another git repository), it prints an error and exits 1 because stale-hash
detection needs this project's history; run it from a clone for claim **V07**.
Without a matching git top level, the unittest suite runs the same cases but
**fails 2** git-history checks and **skips 6** (see **V02** in
[CLAIMS.md](CLAIMS.md)); run it from a clone for the passing result.

The validator checks registry structure, cross-references, and local Markdown
file/heading links. In a Git checkout it also checks that Git neither tracks nor
stages the owner's attestation file, and fails if `git` is missing or refuses
the repository. It does not check external availability, scientific truth,
dataset contents, or access rights. See the [registry guide](registries/README.md).
With R and jsonlite, `Rscript --vanilla tools/check_panel_name_tokens.R` checks
the token expectations of the panel-name tests against R's own `make.names`. It
is offline, prints only counts and is not part of the Python suite.

The network commands `python3 tools/audit_pdc_metadata.py` and
`python3 tools/audit_published_cohorts.py` rerun the public catalog comparison
and pinned supplemental membership checks in memory. They print aggregate JSON
only and are separate from the offline checks. Neither establishes independence
from upstream preprocessing or reproduces model performance.
`python3 tools/audit_matrix_headers.py` reruns the bounded matrix-header to
clinical-label diagnostic; it reads no abundance rows and emits aggregates only.
`python3 tools/audit_author_archive.py` verifies the recovered discovery input's
header linkage using bounded ZIP ranges and exact clinical/score-key joins.
`python3 tools/audit_author_features.py` checks the complete selected member
in memory for CRC, hashes and exact panel coverage under the documented bounded
inspection scope; it emits no source rows or abundance values.
`python3 tools/audit_panel_names.py` counts pinned panel symbols that R's
`make.names` would alter. It downloads the hash-pinned MMC4 workbook into memory,
parses only the panel worksheet (and the workbook's shared-string table) and
prints counts, no symbols.
`python3 tools/audit_validation_panel_coverage.py` counts exact 64-panel
coverage in the pinned MMC1 per-cohort protein association lists in memory and
prints counts and fingerprints only.
These audits, like `python3 tools/verify_published_auc.py`, read patient-level
clinical or linkage metadata, published scores or the full matrix member in
memory. They follow the bounded-inspection rule in the
[agent guidance](AGENTS.md): in memory, aggregates only, recording what was read
and why. They are not routine offline checks.

To build and test the isolated R pipeline on abstract fixtures, follow the
[synthetic validation commands](docs/pilot-001-synthetic-validation.md#commands).
The synthetic runner has no dataset path or URL option. The
[source-adapter and runtime-probe commands](docs/pilot-001-source-adapter.md#commands-and-continuation)
also operate without research inputs.

## Decisions still needed

Repository **code** is MIT and **text/site content** is CC BY 4.0 ([LICENSE](LICENSE));
third-party study files and upstream paper content retain their own terms
([NOTICE](NOTICE)). Before study-data execution on the MacBook: macOS preflight
**(b)**, no row-level leakage through the run **(c)**, A2 option B, and A3
implementation remain open; attestation **(a)** is met for **2026-11-05 only**
([roadmap](docs/roadmap.md), [data-use](docs/pilot-001-data-use.md)). Before ingestion or execution,
review access and reuse terms, pin corrected supplemental materials, resolve
patient overlap, and assess computational requirements. Domain interpretation
remains separate; external scientific review is deferred and any result must be
labelled **not externally reviewed**. Recruiting reviewers remains deferred.
Public-source investigation can continue independently under the
[roadmap](docs/roadmap.md) and [reconstruction contract](protocols/pilot-001-independent-reconstruction.md),
within the owner conditions in the [agent guidance](AGENTS.md).
