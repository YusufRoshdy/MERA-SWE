# Evaluation, contamination, and a publishable research design

Research cutoff: **2026-10-03**. This is a proposed protocol, not a report of experiments already run. The official competition rules and schedule take precedence over the research suggestions here. No challenge gold patch, injected evaluation test, test configuration, or task-specific fixing PR was read for this chapter. Primary evidence and reading depth are registered in [sources](sources/training_evaluation.json) and the [reading log](reading_logs/training_evaluation.md).

## 1. Winning and establishing a scientific result are related but distinct

The competition asks for correct agent-produced patches under its rules. A paper asks whether a reproducible mechanism improves software repair beyond the tasks used to design it. We should pursue both with one carefully logged system, while separating competition development from confirmatory research evaluation.

The public challenge currently has 49 tasks: 18 Go, 16 Python, 15 PHP. Each solved task changes the aggregate by **2.0408 percentage points**. Public-phase debugging is permitted by the competition website, while each scored run still uses one attempt per task. Later private phases and new languages create a more meaningful generalization test. Details and unresolved interpretations belong in the rules chapter; public permission to debug should not be interpreted as permission to inspect forbidden answer artifacts.

A good competition result may be worth a challenge report. A strong research paper additionally needs a focused hypothesis, independent evaluation, controlled baselines, statistically interpretable differences, and released artifacts. “Our ensemble scored highest” is useful engineering evidence but is not automatically a general scientific contribution.

## 2. The 2026 benchmark-validity landscape

Benchmark numbers must be interpreted as measurements made by imperfect instruments, not as exact rankings of engineering intelligence.

| Evidence | What was reported | Appropriate inference |
|---|---|---|
| [TE15 OpenAI Verified audit, Feb 23, 2026](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/) | Audited 138 tasks that o3 did not consistently solve across 64 runs; 59.4% of that selected subset had material test/specification issues. Also reports evidence of memorized task or solution content. | The failure-enriched sample is not a random estimate that 59.4% of all 500 tasks are broken. Exposure and test mismatch can distort frontier comparisons. |
| [TE16 OpenAI Pro audit, Jul 8, 2026](https://openai.com/index/separating-signal-from-noise-coding-evaluations/) | On the 731-task public split, automated review and human annotation identified 200 and 249 problematic tasks respectively. OpenAI withdrew its earlier recommendation to adopt Pro. | Switching from Verified to Pro is not sufficient to settle validity. The analysis is a primary provider audit with its own sampling/review assumptions. |
| [Pro V2 update, Sep 22, 2026; V17 in verification sources](https://labs.scale.com/leaderboard/swe_bench_pro_public_v2) | Maintainers released a revised 642-task public split with instruction corrections and a locked clean-regrading protocol. | The July audit concerns the earlier split. Neither its defect rate nor old model scores can be transferred directly to V2; independently audit the revised artifact. |
| [TE11 SWE-bench Live](https://arxiv.org/abs/2505.23419) | Initial release contains 1,319 tasks from 93 repositories with reproducible environments and continuous collection. | Freshness helps, but a performance drop can also reflect repository, difficulty, and scaffold changes. |
| [TE09 SWE-rebench](https://arxiv.org/abs/2505.20411) | Continuous collection supports fresh evaluation alongside a large training release. | Freeze the collection date and model identity. A public training corpus is not a held-out evaluation merely because it shares the same project name. |
| [TE10 SWE-rebench V2](https://arxiv.org/abs/2602.23866) | Automated multilingual setup, repeated outcome validation, issue-clarity filtering, and diagnostic metadata. | Useful infrastructure; automated filtering and successful execution do not prove semantic task validity. |
| [TE23 DeepSWE benchmark, Jul 8, 2026](https://arxiv.org/abs/2607.07946) | 113 original tasks in 91 repositories/five languages, with purpose-built verifiers; authors report much lower judge–verifier disagreement than Pro. | Original tasks and behavioral verifiers are promising; independent judging is still imperfect and the suite is relatively small. |
| [TE17 Saving SWE-Bench](https://arxiv.org/abs/2510.08996) | Mutates issue-style prompts toward developer-style requests and observes substantial performance changes. | Prompt form and information content are meaningful dimensions; changed difficulty does not by itself isolate memorization. |
| [TE18 Harness or Model?, Sep 2026](https://arxiv.org/abs/2609.11987) | Paired same-model harness comparisons on a private suite; wide intervals, subgroup differences, and corrected cost telemetry. | Control the harness and inspect accounting. An inconclusive average does not prove harnesses are equivalent. |

For MERA, there are at least four possible explanations for a failed official task: the agent is wrong; its patch is behaviorally correct but the evaluator is too narrow; the issue is underspecified; or infrastructure failed. The official score remains authoritative for the competition. A paper can investigate these categories on permitted external tasks and, after the competition, on any released challenge material the organizers authorize. During the challenge, do not inspect prohibited test artifacts to adjudicate these categories.

## 3. Observation boundaries and leakage prevention

### 3.1 Define the solver's permitted information

The solver receives the issue and the allowed repository snapshot and can use its visible files, ordinary tests, and permitted tools. It must not access gold solutions, evaluation-test patches, hidden-test identifiers/configurations, example-submission fixes, or task-specific upstream resolutions. This applies to every component: repair model, test generator, reviewer, retriever, memory system, and subagent.

Separate permissions at the filesystem/process level where practical, not only through a prompt. Mount only the intended repository and ordinary environment; keep scoring artifacts outside the solver's view. Log network access and define a task-independent documentation policy. If browsing is allowed, fetching official language documentation is different from searching for the issue's merged fix; the latter crosses the answer boundary. Disable unconstrained repository-history or web retrieval where it could recover reference fixes.

Keep any permitted infrastructure oracle check under an independent operator and disclose it. An oracle smoke test should never become a mechanism for copying reference behavior into solver development. The official starter recommends oracle validation, but the agent development process should not inspect its solution patch or leak resulting evaluation details into prompts.

### 3.2 What constitutes contamination

| Type | Example | Mitigation |
|---|---|---|
| Exact task exposure | The same issue and patch in fine-tuning | Match IDs/commits; exclude before generation |
| Near-duplicate exposure | Backport or renamed fork of the same defect | Fork lineage, patch similarity, semantic review |
| Temporal leakage | Repository snapshot includes a later fix or tests | Pin pre-task commit and source date |
| Evaluation-feedback leakage | Choosing prompts after viewing hidden-test names | Restrict scoring access; log allowed feedback |
| Memory leakage | A prior task's answer stored in a shared retrieval bank | Frozen provenance-tracked memory; task isolation |
| Synthetic-description leakage | Issue generated from the fix reveals exact implementation | Mark origin, audit specificity, filter separately |
| Selection leakage | Selecting candidate by official reward | Select only with permitted visible evidence; official evaluator scores the final patch |
| Human intervention leakage | Researcher manually repairs a failed final-evaluation patch | Preserve original output; report human-assisted condition separately |
| Model pretraining exposure | Provider trained on public benchmark fixes | Fresh/privately authored evaluation; qualify unknown training exposure |

Repository-disjoint training cannot remove unknown pretraining exposure in a closed model. Date-based splits cannot remove all pipeline leakage if a provider continues updating a model alias. “Contamination-controlled” or “reduced exposure risk” is usually more defensible than “contamination-free.” Record the evidence for each guarantee and what remains unobservable.

### 3.3 Split policy

Use an external training pool, an external development pool, a held-out calibration pool for confidence/threshold selection, and a final research pool. Splits should be fixed at repository level where feasible, with issue families/backports kept together. For temporal transfer, use a later task period in addition to repository separation. Do not tune the method on every dataset then report all as independent tests.

The 49 public MERA tasks are competition development data once their scores influence choices. Report that honestly. A useful paper can show a public-development learning curve, then emphasize frozen results on private stages and untouched external data. Preserve all public runs and configuration changes, including abandoned variants; omitting them hides the effective search budget.

## 4. A concrete experimental design

### 4.1 Main research question

Recommended starting question: **Can adaptive evidence collection improve multilingual repository repair under a fixed execution budget, and does that improvement transfer to unseen languages and repositories?**

This focuses on a mechanism relevant to the challenge without requiring full model training. Alternative questions around learned verification or language-balanced training are developed in the training chapter. Select one primary question before a large evaluation. A paper that tests every possible idea without a primary hypothesis will be difficult to interpret.

### 4.2 Systems and baselines

| System | Purpose |
|---|---|
| B0: minimal general-purpose agent | Establish a transparent baseline with the same base model and permitted tools |
| B1: strong existing open scaffold | Demonstrate improvement over a credible system, not only a weak implementation |
| B2: fixed reproduction-and-regression workflow | Tests whether ordinary disciplined verification explains the gain |
| B3: more compute without the proposed policy | Controls for extra tokens, tests, or wall time |
| Proposed system | Adds the specific evidence-allocation/selection mechanism |
| Ablations | Remove one component at a time while keeping other settings fixed |

If comparing models, include a matched-harness comparison and label native-harness results separately. A native harness may be the strongest product configuration, while a shared harness is better for attributing differences to the model. Both are informative, but they answer different questions.

For stochastic algorithms, use shared task sets and repeat seeds on external evaluation. Do not obtain multiple official challenge attempts merely to estimate variance if the rules prohibit it. Separate research replication from competition submission.

### 4.3 Proposed datasets and scale

- **Engineering pilot:** 30–60 external tasks, roughly balanced across Go/Python/PHP and several repositories. Purpose: find broken infrastructure and estimate variance; it is not a strong final result.
- **Main external evaluation:** target roughly 300–600 tasks across many repositories, including meaningful Go and PHP representation. Final size depends on the estimated paired effect, discordance, repository clustering, and budget; this is a planning range, not a power guarantee.
- **Unknown-language evaluation:** hold out one or more languages from method-specific training and calibration. Prefer predeclared languages with executable suites and adequate task count.
- **Fresh temporal evaluation:** freeze a snapshot of a continuously collected suite, documenting task dates and model release/version dates.
- **Official challenge:** one authorized attempt per task per run under the actual rules, with private-phase results reported separately from public tuning.

[SWE-bench Multilingual](https://www.swebench.com/multilingual.html) contains 300 curated tasks across nine languages, including Go and PHP; its published list contains 42 Go and 43 PHP tasks. Those are useful external coverage candidates after repository overlap is checked. The benchmark does not contain Python, so add a separate Python sample rather than mislabeling the suite. [TE13]

Do not automatically combine different benchmarks into a single percentage. The mix becomes part of the metric. Report per-suite performance, a predeclared aggregate, language macro-average, and pooled micro-average. Small language slices deserve intervals and counts, not claims of definitive language ranking.

### 4.4 Freeze manifest

Before confirmatory runs, commit a manifest containing:

1. Dataset names, revisions, task IDs, repository identities, image digests, and exclusion rules.
2. Model identifiers, weights or provider versions, inference endpoint, context limits, temperature and other sampling settings.
3. Agent/scaffold commit, prompt hashes, tool definitions, memory snapshot, dependency lock, and container/runtime versions.
4. Per-task wall time, CPU/RAM limits, token/cost caps, internal-candidate rules, stopping rule, and timeout handling.
5. Primary metric, secondary metrics, statistical comparison, seeds, planned subgroup analyses, and correction for multiple comparisons.
6. Data access policy, allowed browsing policy, training-overlap audit, and provenance of any synthetic data.
7. Failure adjudication rules and a statement that official scores will not be retrospectively edited.

Pre-registration can be a dated immutable repository commit or a public registry; it need not become bureaucracy. Its purpose is to make post hoc decisions visible. If a genuine harness bug forces a change, version the protocol and rerun the affected conditions symmetrically where permitted.

## 5. Metrics that explain performance

The primary metric is the proportion of tasks whose final submitted patch passes both the required issue tests and regression criteria. For external research, also report:

| Metric | Why it matters | Common mistake |
|---|---|---|
| Official resolved count/rate | Matches the competition objective | Replacing it with a hand-selected “valid subset” |
| Paired net wins and losses | Shows which tasks changed outcome | Comparing only unpaired percentages |
| Build/apply success | Distinguishes edit mechanics from semantics | Calling malformed patches reasoning failures |
| Visible reproduction rate | Tests whether the system established a meaningful symptom | Counting any failing command as reproduction |
| Regression introduction | Quantifies harmful changes | Reporting only fail-to-pass improvement |
| Generated-test validity/discrimination | Measures value of added checks | Treating coverage or test count as quality |
| Candidate oracle rate, where permitted | Measures search headroom | Presenting it as selected final performance |
| Selection regret | Correct candidate existed but wrong one was chosen | Hiding ranking failures inside generation failures |
| Wall time and timeout fraction | Critical under an hour cap | Reporting tokens while ignoring slow test suites |
| Actual billed cost | Reflects cache and provider semantics | Multiplying all input tokens by uncached prices |
| Cost per solved task | Operational efficiency | Excluding costs of failures/retries |
| Calibration and risk at acceptance | Needed for routing/stopping | Using judge confidence without validation |

Keep gross input, cached input, output/reasoning tokens, retries, failed API calls, tool latency, and compute costs separately. Preserve raw provider usage records so cost can be recomputed if pricing or telemetry semantics change. A resource-allocation algorithm can reduce tokens while increasing wall time, or vice versa.

Define “infrastructure failure” before seeing outcomes. Show the official score with those failures counted as the evaluator does, plus a secondary diagnostic breakdown. If an external evaluation excludes irrecoverably broken tasks, publish the exclusion list, criteria, and both denominators. Apply identical rules to every system.

## 6. Statistical analysis suitable for 49 tasks and larger studies

### 6.1 What 49 tasks can and cannot show

The official leaderboard is an exact count on a fixed set; it does not need a confidence interval to determine the winner. Confidence intervals become relevant when we infer performance on future tasks or repeat stochastic runs.

For illustration, a hypothetical 40/49 result is 81.63%, with an approximate 95% Wilson interval of **68.6%–90.0%** under an independent-task binomial model. A hypothetical 41/49 is 83.67%, interval **71.0%–91.5%**. These intervals are not a paired significance test and do not account for repository clustering. A hypothetical 12/15 language result is 80%, interval **54.8%–93.0%**. Small language differences should therefore be interpreted cautiously.

These values were computed for this report using the standard Wilson formula; they are illustrative calculations, not observed experiment results.

### 6.2 Paired comparisons

For two systems on the same tasks, record four counts: both solve, only A solves, only B solves, neither solves. The discordant pairs carry the evidence about an improvement. For small samples, an exact McNemar/binomial test on those pairs is preferable to treating the two percentages as independent. Its nominal p-values assume independent task pairs and, under the null, equal probabilities for the two directions of discordance. Repository dependence or repeated seeds require a design-aware analysis rather than treating every outcome as an independent pair.

Illustrative two-sided exact p-values:

| New-only wins | Baseline-only wins | Net improvement | Exact p-value |
|---:|---:|---:|---:|
| 4 | 0 | +4 tasks | 0.125 |
| 5 | 0 | +5 tasks | 0.0625 |
| 6 | 0 | +6 tasks | 0.03125 |
| 10 | 3 | +7 tasks | 0.0923 |
| 12 | 3 | +9 tasks | 0.0352 |

These examples show why “we gained four tasks” and “we demonstrated a robust generalizable gain” are different statements. Do not use a significance threshold to erase a practically useful competition gain; report effect size, uncertainty, and the limited sample honestly.

For larger studies, report paired bootstrap intervals for the difference, resampling at the repository level if tasks share repositories. Use hierarchical resampling for tasks and repeated seeds when justified. If only a few repositories exist, repository-level uncertainty will itself be unreliable; disclose that limitation. A mixed-effects logistic model can examine language or difficulty interactions, but it is secondary analysis, not a magic fix for small sample size.

### 6.3 Repeated seeds and multiple variants

Run multiple seeds on external tasks to estimate stochastic variation. Average per-task success before estimating task-distribution uncertainty, or use a hierarchical analysis that preserves the task/seed structure. Do not count five seeds on the same issue as five independent real-world issues.

Select one primary comparison and a small set of primary outcomes in advance. Label broad exploratory comparisons as exploratory; use an appropriate family-wise or false-discovery correction for confirmatory multiple comparisons. Avoid selecting the best seed or variant and reporting its ordinary confidence interval as though selection had not occurred.

Repeated public leaderboard submissions are adaptive model selection. Preserve the number of tried variants and the stopping rule. The private stage or a fresh external set is the appropriate check on the chosen configuration's generalization.

### 6.4 Power planning

Estimate paired discordance from the pilot. A normal-approximation planning formula for detecting difference `d` with two-sided 5% significance and 80% power is `n ≈ [1.96 × sqrt(q) + 0.84 × sqrt(q − d²)]² / d²`, where `q` is the probability that the two systems disagree. It uses variance `q` under the null and `q − d²` under the alternative for a per-task difference taking values −1, 0 or +1. At a five-point target improvement, `q=0.10` implies about 312 tasks and `q=0.20` about 625, rounded up, before allowing for clustering, exclusions, or more stringent multiplicity correction. This approximation ignores discreteness and uncertainty in the pilot estimate of `q`; simulate the exact intended design before fixing the final sample size.

The implication is practical: 49 public tasks may reveal large failures and guide engineering, but a modest method gain usually needs broader evidence. The publication project should budget for evaluation as well as method development.

## 7. Semantic correctness and patch-overfitting analysis

Hidden regression tests are necessary evidence but cannot fully establish semantic correctness. For external research tasks, supplement official evaluation with independent tests and blind review on a stratified sample: accepted patches, rejected patches, disagreements between methods, and cases where generated probes disagree with the official outcome.

Use a behavior-first review rubric:

1. Does the patch satisfy the issue's explicit requirements and examples?
2. Are inferred requirements supported by public code conventions or documented contracts?
3. Does it preserve behavior outside the intended change?
4. Are boundary inputs, failure paths, and supported platform/runtime variants handled?
5. Is an alternative implementation being rejected solely because it differs from the reference?
6. Could a vacuous, hard-coded, or incomplete implementation pass the available tests?

Use at least two independent reviewers when possible, blinded to system identity and official result for the first pass. Resolve disagreements with a documented adjudication process. Report agreement and examples without claiming that reviewer consensus is perfect truth. Reference-patch similarity is not the correctness criterion.

Additional methods include metamorphic properties, differential testing against an independent implementation when a trustworthy one exists, property-based testing, mutation testing, static analysis, and bounded symbolic checks for small critical functions. Each has limits. Differential testing can preserve a shared bug; properties can encode a mistaken assumption; mutation adequacy measures sensitivity to chosen mutants, not all faults. The experiment should assess whether these techniques find *additional meaningful counterexamples*, not simply whether they produce more artifacts.

For generated tests, distinguish four outcomes: valid and discriminating; valid but nondiscriminating; invalid/unexecutable; and toxic, where an unsupported expectation rejects a correct patch. The last category is especially important for patch selection. An independent test generator should not simply translate the current patch into assertions that confirm itself.

## 8. Publication directions with specific experiments

| Candidate contribution | Core hypothesis | Minimum convincing design | Main novelty risk |
|---|---|---|---|
| Adaptive evidence allocation | Choosing the next check improves success at fixed time/cost | Strong fixed workflow, equal-budget controls, multilingual external holdout, action-level analysis | Generic tool orchestration already abundant |
| Verification under language shift | Confidence and selection can transfer across ecosystems | Leave-one-language-out training/calibration, candidate-generator shift, toxicity audit | Merely applying an LLM judge is established |
| Multilingual repair curriculum | Repository diversity and language balance improve unknown-language repair | Same base model/data-token budget; language and repo ablations; frozen unseen-language test | “More data improves score” has little novelty |
| Procedural memory vs fine-tuning | Memory gives competitive adaptation per acquisition dollar | Equal information/budget, shuffled-memory control, frozen and online protocols | Retrieval-augmented experience is prior art |
| Evaluation-quality study | Specific test/spec defects distort method ranking | Independent blind adjudication, representative sampling, original and diagnostic scores | Provider audits and dataset-cleaning papers already exist |
| Reproducible competition system | A transparent system performs competitively across public/private stages | Full logs/configuration and post-competition reproducibility | Better fit for challenge/workshop report than a broad main-track claim |

A compelling paper should make a small number of falsifiable claims. For example: “At the same wall-time cap, an evidence policy improves task resolution and reduces regression-inducing patches across three languages; the gain persists on repositories excluded from training.” It should not claim to solve software engineering generally from one leaderboard.

Useful negative results are publishable when controlled and informative: learned judges fail to transfer; memory improves Python but harms PHP; a stronger generator leaves selection as the bottleneck; or generated tests reduce score through unsupported expectations. Preserve those outcomes rather than discarding them during system tuning.

## 9. Venue and timing realism

The [ICSE 2027 research-track page](https://conf.researchr.org/track/icse-2027/icse-2027-research-track) lists an abstract deadline of June 23, 2026 and paper deadline of June 30, 2026. Those dates precede this research cutoff. A new paper from the upcoming challenge results cannot be promised an ICSE 2027 main research-track submission under that closed cycle.

Possible routes include a challenge report or associated workshop if an organizer announces one, a later software-engineering conference cycle, an AI/SE workshop, or a journal submission. Exact venue fit, current deadlines, page limits, artifact requirements, and dual-submission rules must be verified after the contribution and expected result date are known. No unverified future deadline is asserted here.

A sensible sequence is to record the system and preregister the core analysis now, compete with a frozen version for each stage, write a reproducible technical report after results, then expand independent evaluation and submit to a suitable open venue. Winning strengthens the story; the paper should remain meaningful if the final rank is lower than hoped.

## 10. Artifacts to collect from the first experiment

- An immutable run manifest and the exact command/configuration used.
- Allowed solver observations, tool calls, timestamps, token usage, errors, retries, and final patch hash.
- Raw and normalized scoring outputs, kept outside future solver context.
- All external-training data manifests, filtering decisions, licenses, and overlap-audit reports.
- Generated tests, their provenance, and test-validation outcomes.
- Candidate-selection decisions and scores when the protocol allows candidates.
- Hardware/runtime details and CPU/RAM pressure, especially for emulated versus native execution.
- A decision log linking each method change to development evidence, not hidden final-evaluation outcomes.
- A reproducibility README that distinguishes a fresh run from replaying archived traces.
- A release review for credentials, private data, restricted datasets, and competition publication timing.

The most valuable habit is to retain enough evidence to distinguish a real algorithmic improvement from a changed prompt, a stronger model, a lucky seed, a broken environment, or a different bill. That discipline supports both a competitive system and a credible paper.
