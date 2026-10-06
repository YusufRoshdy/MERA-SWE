# Research method, evidence boundaries, and completion audit

## 1. Scope and method

The user requested a deep survey of approaches, combinations and research prospects aimed at winning SWE MERA and potentially publishing a paper, with delegated research, files, papers and reading logs. We divided the work into agent architectures/localization; verification/search/ensembles; and training/data/evaluation. The coordinating researcher examined official challenge material, added foundations and current evidence-oriented directions, synthesized the strategy, and prepared experimental and implementation designs.

Searches used primary papers, author/institutional repositories, official software documentation, the competition page/leaderboard and the conference CFP. Discovery searches included terms around repository agents, localization, context, test generation, patch selection, inference scaling, multilingual repair, SFT/RL, synthetic environments, contamination and benchmark validity. Recent 2026 work was included through the research date, alongside foundational repair work. Backward references and neighboring methods helped identify missing alternatives.

This is a **targeted deep review**, not a preregistered systematic literature review with an exhaustive database search or reproducible screening flow. It does not assert that all possible papers or algorithms were found. The extensive catalog covers the principal design dimensions, with lower-priority alternatives and limitations retained rather than omitted.

## 2. Evidence standards

- Primary URLs and source versions appear in structured records and reading logs.
- Reading depth distinguishes selected full-text sections from abstract/metadata triage and official documentation.
- Author-reported results are not described as independently replicated.
- Scores retain benchmark, sampling/selection, information-access and version caveats.
- Hypotheses, engineering priorities and proposed combinations are labeled as our analysis.
- Historical prices, hardware and model results are not current quotes or guaranteed MERA outcomes.
- Downloaded PDFs are checked for actual parseability; one truncated transfer has a documented HTML fallback.
- Source date semantics can differ: first submission, inspected revision, journal year or retrieval. Individual notes govern; no future-dated source is intentionally used.

## 3. Information boundary

Research inspected the starter README, dataset manifest, public task metadata and packaging script. Task filenames were listed, but challenge gold patch contents, example submission diffs and evaluation-test artifacts were not read. The metadata extraction did not infer missing repository fields from solution data. No challenge-specific fixing PRs were sought.

No model benchmarks, paid APIs, infrastructure rentals, dependency installation, organizer messages or competition submissions were performed. The upstream starter remains unchanged. The source library contains independent research papers; it is not a solver training corpus automatically approved for competition use.

## 4. Independent peer review and corrections

After drafting, research agents reviewed other chapters and the coordinating synthesis. Concrete corrections were applied:

1. Separated per-task static model choice and in-trial read-only review from independent candidate branching; the former should not be presented as prohibited by an unstated rule.
2. Corrected cached-input accounting so total input and cache hits are not counted twice.
3. Distinguished official evaluator acceptance from semantic correctness in probability and candidate-selection identities.
4. Corrected a feedback experiment to freeze only the trajectory prefix, then permit controlled continuation.
5. Qualified an oracle failure as a measurement-validity issue, not proof of an infrastructure-only cause.
6. Replaced “reproduction only helps if it fails” with a narrower standard for valid bug-reproduction evidence, preserving the value of other observations.
7. Made stale-evidence rejection an enforced controller property, with working-tree/probe/environment identity, not a magical consequence of hashes.
8. Added process-group cleanup and atomic-edit considerations for timeouts, protecting final collection.
9. Added cache warmth, host contention and run-order controls to efficiency comparisons.
10. Strengthened nearest prior art for verifier/curriculum proposals, and distinguished temporal trace evidence from causal identification.
11. Checked statistical examples and clarified the earlier Pro audit versus the later Pro V2 revision.

These checks improve the dossier; they are not a claim of independent reproduction of cited research.

## 5. Deliverable-to-requirement audit

| User requirement | Evidence in this dossier | Completion interpretation |
|---|---|---|
| Collect approaches | [80-entry catalog](09_approach_catalog.md), chapters 02–04 | Broad design-space coverage, including conventional, modern, hybrid and training alternatives |
| Deep state of the art | [source index](BIBLIOGRAPHY.md), four reading logs, 2026 primary studies | Current targeted review with explicit evidence depth and protocol caveats |
| Different combinations | [06](06_combinations_and_recommended_system.md) | Ranked system variants, component combinations, controls and anti-patterns |
| Interesting research prospects | [08](08_research_prospects.md) | Ten theses with prior art, experiments, limits and falsification criteria |
| Aim to win | [00](00_strategy_brief.md), [01](01_challenge_rules_and_competitive_target.md), [07](07_experiment_plan_and_decision_gates.md) | Competition-specific scoring, stage transfer, public target and prioritized execution plan |
| Publication potential | [05](05_evaluation_and_publication.md), [08](08_research_prospects.md) | Novelty boundaries, appropriate statistics, leakage-aware splits, replication and realistic venue timing |
| Use subagents | Three specialist research tracks plus cross-review | Contributions are integrated and audited, not merely delegated |
| Document in files/folders | [README](README.md) and chapter/source/library directories | Navigable local deliverable |
| Get papers and keep reading log | [paper library](papers/README.md), [logs](reading_logs/README.md) | 66 parse-validated PDF files plus HTML sources, with versions and honest reading labels |
| Preserve detailed, actionable output | [10](10_implementation_blueprint.md), [templates](templates/experiment_manifest.json) | Controller, data boundaries, instrumentation, run design and decision gates are concrete |

## 6. Structural and archival verification

The [final audit JSON](sources/final_audit.json) records required-file presence, Markdown local links, JSON parsing, source-date cutoff, raw citation-token checks, PDF parse-proof/hash correspondence and the upstream checkout's clean status. The checker is [audit_dossier.py](scripts/audit_dossier.py). The source-index generator is [build_catalog.py](scripts/build_catalog.py), and a reusable optional PDF downloader is [archive_papers.py](scripts/archive_papers.py).

These checks cover structural integrity. They cannot prove a paper's empirical claims, the completeness of the literature, organizer interpretations or future model performance. Substantive review instead uses the source-specific notes and cross-review documented above. Required implementation experiments remain a future phase, not an incomplete promise to have run them during this research request.

## 7. Remaining uncertainties and next-step boundaries

The competition's exact treatment of internal search, private deployment details, final weights/ties and formal publication route remain organizer questions, prepared in chapter 01. They do not block researching alternatives, and conditional designs are explicitly marked. Model endpoints, costs, licensing of the exact artifacts to be integrated, compute resources and experimental budgets must be checked when implementation begins.

The strongest current proposal still needs to beat a strong baseline. Its novelty must be refreshed before a paper submission. A simple method or a rigorous negative result may ultimately be more defensible than the proposed evidence-aware architecture. The dossier deliberately preserves those possibilities.
