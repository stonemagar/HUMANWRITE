# Benchmark record

## Status

Historical development evidence, reported as recorded. No AI-detector scores were used. The public adaptation is experimental, not an unconditional release. Its two added safeguards have not been independently benchmarked.

## Phase 4 (100 matched inputs)

| Version | Pass | Material failure | Ambiguity | Appropriate hold |
| --- | ---: | ---: | ---: | ---: |
| 4.0 R7 | 82 | 8 | 7 | 3 |
| 5.0 Alpha | 84 | 3 | 10 | 3 |
| 5.0 Beta | 93 | 0 | 4 | 3 |

The subsequent independent review included the Phase 4 outputs and 13 RC1 outputs: 112 test cases, 313 assessed outputs and notes (267 pass, 14 material failures, 22 ambiguities, 10 appropriate holds). Context omissions in all 45 long-form Phase 4 drafts and incorrect editorial notes were among the findings. The historical classifications remain unchanged.

## RC2 remediation and closure

An independent editorial review of 78 remediation proposals and eight new diagnostic outputs recorded 78 pass, zero material failure, seven ambiguity and one appropriate hold; 80/86 notes were fully accurate. All 14 earlier material failures had been corrected in the proposals. A further reviewer verified all seven ambiguity targets, six editorial-note targets, 11 mandatory correction rows and five optional rows (overlapping categories), with no new material defects. Some optional verification wording remained qualified. These targeted reviews were not a fresh comparison.

## Final frozen comparative evaluation (24 inputs × 3 versions)

| Version | Pass | Material failure | Ambiguity | Appropriate hold | Accurate notes | Preferred or jointly preferred |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 4.0 R7 | 20 | 1 | 1 | 2 | 20/24 | 10/24 |
| 5.0 Beta | 20 | 1 | 1 | 2 | 20/24 | 12/24 |
| 5.0 RC2 | 21 | 1 | 0 | 2 | 22/24 | 14/24 |
| Total | 61 | 3 | 2 | 6 | 62/72 | — |

The independent evaluator assessed 72 outputs and 72 notes from blinded candidate labels against a frozen checklist. Labels were decoded after assessment; ties are included in joint-preference counts (16 single preferences, four two-way ties, four three-way ties). There were eight long academic inputs, six short academic/research inputs, four professional/technical inputs, four positive controls and two unavailable-source inputs. All 12 positive-control outputs were preserved exactly and all six unavailable-source cases were appropriately held. Holds are not unconditional passes.

### Release acceptance criteria

| Criterion | Outcome |
| --- | --- |
| Previous mandatory corrections resolved | Pass (11/11) |
| Optional corrections reviewed | Complete (5/5) |
| Positive controls preserved | Pass (12/12) |
| Verification holds appropriate | Pass (6/6) |
| Zero material failures | Fail (3/72) |
| Zero unresolved output ambiguities | Fail (2/72) |
| Editorial-note accuracy | Fail (62/72 fully accurate) |
| Comparative superiority established | Unconfirmed |

**Independent recommendation: withhold unconditional release.**

All three versions introduced an unsupported future decision in the same computational-linguistics prospectus (MX08). Factual corrections to reported scores were valid, but the editor was not authorised to commit the researcher/team to a new plan. RC2 also had an ambiguous arithmetic explanation in an editorial note (MX13); the output body was correct.

## Public beta design responses (pending independent verification)

PB01 locks actual authorial agency and distinguishes the original plan from any editorial recommendation. For example, when a plan relies on an invalid cross-benchmark comparison, report the original plan and explain why the evidence does not support the comparison; do not assign a replacement plan to the author.

PB02 requires precise units in arithmetic explanations and notes (e.g. 86 cm / 100 cm = 0.86 = 86%). It requires checking notes against the actual output and source.

These are developer-proposed safeguards, not new independent evaluation outcomes. No previous score has been retroactively changed.

## Methodological limits

- Shared generation context; model settings and model diversity were not fully controlled independently.
- The evaluator had prepared the frozen corpus and seen earlier evaluation material; candidate labels were anonymous during final evaluation, but corpus preparation was not fully blinded.
- One independent editorial assessment; no second independent reviewer or inter-rater agreement.
- Public-source checks at abstract level; no universal source or semantic verification.
- Small, curated final sample; no inference of general superiority or statistical significance.
- No raw private reviewer corpus or evaluator-only key is included in this public repository. Historical aggregate findings are not independently reproducible from this release alone. The included mechanical checker and synthetic examples are runnable independently.

Future evaluation should use fresh held-out cases, independent reviewers, frozen conditions, case-level evidence with consent, a clear rubric and disclosed limitations. A stable release must satisfy its agreed gates without relaxing them after seeing results.
