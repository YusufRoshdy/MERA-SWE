# Reading log: challenge foundations, frontier hypotheses, and classical repair

Read on 2026-10-03. Scores are source-reported, not reproduced. **Focused full text** means the indicated sections/tables were inspected, not that every appendix was read. **Triage** means abstract, metadata or introductory material only. Download and reading depth are separate. Our transfer suggestions are hypotheses.

## R01 — SWE-MERA original paper

- Source: [2507.11059v1](https://arxiv.org/html/2507.11059v1); [local PDF](../papers/collected/swe_mera_2025.pdf).
- Depth: focused full text—construction funnel, Aider evaluation, diagnostic metrics and limitations.
- Evidence: the original work presents dynamic issue collection and a 300-task available sample, with diagnostics separating localization, valid patch production and regression behavior.
- Boundary: it is not the current challenge's 49-task multilingual package. Dynamic collection reduces some exposure risks but does not establish that all tasks or model training are uncontaminated.
- Our use: retain separate failure-stage measurements and task/version provenance. Do not use old model rankings as a current model shortlist.
- Next reading for implementation: actual collection and validation code; not required to design the competition solver.

## R02 — RepairAgent

- Source: [2403.17134v1](https://arxiv.org/html/2403.17134v1); [local PDF](../papers/collected/repairagent_2024.pdf).
- Depth: focused full text—finite-state tool control, middleware and evaluation.
- Evidence: the inspected version evaluates 835 Java Defects4J bugs and reports 186 plausible versus 164 correct repairs, using test outcomes and reference/manual semantic assessment. Its implementation uses GPT-3.5 and Java-specific tooling.
- Boundary: those categories and information access are different from MERA pass@1; historical API cost is not a current quote.
- Our use: test finite-state control and reliable tool feedback as separable components. Restrict all diagnostics to the permitted issue/repository information.
- Open question: do current shell-trained models benefit from richer state constraints or merely incur overhead?

## R03 — SWE-Skills-Bench

- Source: [2603.15401v1](https://arxiv.org/html/2603.15401v1); [local PDF](../papers/collected/swe_skills_bench_2026.pdf).
- Depth: focused full text—construction, Table 2, experimental setup and discussion.
- Evidence: preliminary paired skill/no-skill evaluation with Claude Code/Haiku 4.5 across approximately 565 requirement-driven tasks; reported aggregate improvement is 1.2 points. Many individual skill conditions already have perfect baseline scores.
- Limitations: ceiling effects, generated requirements/verifiers, small per-skill samples and a work-in-progress label. Placement descriptions vary between methodology and setup; reproduction should inspect the actual harness.
- Our use: benchmark selective procedures against no-skill and length-matched generic context. The study does not prove skills never help repair.
- Open question: can version-aware skill selection improve truly unfamiliar tool usage without adding irrelevant context?

## R04 — TrajSpec

- Source: [2607.07882v1](https://arxiv.org/html/2607.07882v1); [local PDF](../papers/collected/trajspec_2026.pdf).
- Depth: focused full text—evidence hierarchy, repository review, main experiments and threats.
- Evidence: an exploratory trajectory supports a refined issue specification; the downstream Mini-SWE-Agent V2 result on Lite increases from 41.00% to 59.67% with GPT-5-mini in the reported setup. Other scaffold results use a 100-task sample.
- Limitations: additional exploration/refinement compute; predominantly Python benchmark; changing downstream prompts does not alone isolate end-to-end compute efficiency. The exploratory run is not automatically compatible with MERA one-attempt semantics.
- Our use: test grounded requirement tracking inside one continuous trajectory, with a same-budget generic-summary control.
- Open question: does an online version-aware record preserve benefits without the separate exploratory run?

## R05 — Assurance Envelopes

- Source: [2609.16302v1](https://arxiv.org/html/2609.16302v1); [local PDF](../papers/collected/assurance_envelopes_2026.pdf).
- Depth: focused full text—formal problem, software-derived examples, synthetic experiment and explicit limits.
- Evidence: minimum-cost evidence support is computed over supplied obligations and a typed inference graph. The evaluation includes 249 synthetic graph/cost instances, with independent closure checks.
- Limitations: obligation discovery and rule soundness are assumed; the paper does not demonstrate improved repair agents, lower token cost or faster end-to-end verification. Exact support optimization is not itself a new general optimization problem.
- Our use: represent conjunctions and dependencies between claims, but start with a simpler evidence record. Do not market bookkeeping as a proof of semantic correctness.
- Open question: can automatic evidence/invalidation construction deliver benefits without trusted hand-written obligations?

## R06 — Better Understanding, Better Fixes?

- Source: [2609.04909v1](https://arxiv.org/html/2609.04909v1); [archived HTML](../sources/root_snapshots/hallucination_fulltext.html).
- Depth: focused full text—study design, intermediate-artifact findings, test-error taxonomy and validity discussion.
- Evidence: a Defects4J study distinguishes hallucination in patches from triggering-test, coverage and generated-test claims. Tests can fail for irrelevant reasons or encode wrong expected behavior.
- Limitations: Java/Defects4J setting and selected models; an association between more accurate intermediate artifacts and success does not establish causation. Its error percentages are not MERA error estimates.
- Our use: retain claim provenance and typed test outcomes; audit a blinded subset of intermediate claims.
- Archive note: the PDF transfer was truncated twice. The usable HTML was archived and inspected; the partial PDF is not counted as a valid paper download.

## R07 — Socratic-SWE

- Source: [2606.07412v1](https://arxiv.org/html/2606.07412v1); [local PDF](../papers/collected/socratic_swe_2026.pdf).
- Depth: focused full text—trace-to-skill curriculum, verification, main table, ablations and limitations.
- Evidence: the reported Qwen3.5-9B setup uses 36,000 generated training instances over three iterations, reaching 50.40% on Verified versus a 42.60% base. Skills guide task generation; this is not merely inference-time skill injection.
- Limitations: fixed seed-repository pool, trusted validation set for gradient alignment, and dependence on executable verification. Broad language transfer is not established.
- Our use: a longer-term curriculum baseline; compare against simpler SFT and random/language-balanced synthetic tasks.
- Open question: do targeted failure classes transfer to fresh natural issues and unseen languages, or mostly improve the generator's task distribution?

## R08 — Official challenge page and leaderboard

- Sources: [competition description](https://ods.ai/competitions/swe-mera-challenge), [leaderboard](https://ods.ai/competitions/swe-mera-challenge/leaderboard), archived under [root snapshots](../sources/root_snapshots/manifest.json).
- Depth: full visible description and leaderboard table, on the research date.
- Extracted facts and source conflicts are consolidated in [chapter 01](../01_challenge_rules_and_competitive_target.md), rather than copied here.
- Our use: optimize for private-language transfer, preserve run provenance, and distinguish public debugging from private submission quotas and per-task attempts.
- Unknowns: internal candidate-search interpretation, final weighting/ties, cutoff timezone and formal publication route. Questions are prepared in chapter 01 but have not been sent.

## R09 — Official starter at pinned commit

- Source: [a66dec9](https://github.com/MERA-Evaluation/SWE-MERA-CHALLENGE/tree/a66dec902ecf72d614bd96a3fa0d4ded857ffef7); [local README](../../../upstream/SWE-MERA-CHALLENGE/README.md).
- Depth: README, dataset manifest, public task metadata and packaging documentation; no challenge solution or evaluation-test inspection.
- Evidence: [metadata inventory](../sources/task_metadata.json) records task resources, language/difficulty, missing fields and hashes.
- Our use: benchmark version pinning, allow-list compatibility checks, infrastructure-aware planning and an auditable final artifact.
- Unknowns: practical endpoint integration and full execution behavior remain untested. The inventory is a metadata audit, not a successful Harbor run.

## R10 — ICSE 2027 CFP

- Source: [official research CFP](https://conf.researchr.org/track/icse-2027/icse-2027-research-track).
- Depth: deadlines and review criteria.
- Fact: the new-paper main-track deadline was June 30, 2026, already past at research time.
- Our use: separate challenge participation from a later publication plan. No workshop deadline or challenge proceedings route was verified, so none is promised.

## C01 — GenProg

- Source: [author-hosted journal paper](https://clairelegoues.com/assets/papers/genprog12tse.pdf), 2012.
- Depth: primary abstract and introductory method summary; not a full experimental audit.
- Method: evolutionary candidate generation, test-based validation and reduction of the resulting change.
- Our use: a historical design reference for bounded search and patch minimization. Test-based fitness is vulnerable to incomplete behavioral coverage, and a C-oriented repair implementation is not directly a multilingual repository agent.
- Next reading if pursued: representation, mutation operators, validation budget and external correctness assessment.

## C02 — Prophet

- Source: [author-hosted POPL 2016 paper](https://people.csail.mit.edu/fanl/papers/prophet-popl16.pdf).
- Depth: first page and introductory probabilistic model description; not full experiments.
- Method: learn a patch-ranking prior from successful human changes, then validate ranked candidates against tests.
- Our use: learned ranking is older than modern LLM judges; a new ranker paper needs a specific advance. Consider language-transferable features and strict training/evaluation separation.
- Next reading if pursued: exact feature representation, search-space restrictions, data overlap and ranking failures.

## C03 — Angelix

- Sources: [institutional paper record](https://discovery.ucl.ac.uk/id/eprint/10088929/), [official implementation](https://github.com/msv-lab/angelix), 2016.
- Depth: primary abstract and implementation documentation; not full experiments.
- Method: symbolic-analysis-based patch synthesis, implemented for C with KLEE/Z3.
- Our use: bounded synthesis as a specialist for small grounded contracts; do not confuse proof relative to a contract with correct interpretation of an issue. The original tool is not a drop-in PHP/Go/Python repair engine.
- Next reading: symbolic execution boundaries, supported expressions and multi-location constraint construction.

## C04 — Nopol

- Sources: [paper](https://arxiv.org/abs/1811.04211), [official implementation](https://github.com/SpoonLabs/nopol).
- Depth: primary abstract and implementation documentation; not full experiments.
- Bibliographic caution: online publication/citations use 2016, journal volume is 2017, and the arXiv deposit is 2018. Use the exact target bibliography convention when citing.
- Method: restricted conditional repair using dynamic observations and synthesis for Java.
- Our use: a baseline family for narrowly expressible condition bugs; a broad repository agent must handle much more than this search space.
- Next reading: instrumentation, synthesis constraints, and plausible-versus-correct evaluation before any reproduction.
