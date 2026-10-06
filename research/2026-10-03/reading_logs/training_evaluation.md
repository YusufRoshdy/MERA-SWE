# Reading log: training, multilingual data, evaluation, and publication

Reader: training/evaluation research subagent. Date: **2026-10-03**. Scope: primary sources available by this date. The log records what was actually inspected, not what was merely downloaded. “Selected full text” means specific sections and tables were read; it does **not** claim cover-to-cover reading or independent reproduction.

The numerical evidence is consolidated in [training](../04_training_data_and_models.md) and [evaluation](../05_evaluation_and_publication.md) to avoid duplicating summaries. [Structured source records](../sources/training_evaluation.json) contain dates, primary URLs, PDF URLs, versions and archive paths. Eighteen full-text HTML pages and extracted text files are archived in `sources/training_fulltext/`; [its manifest](../sources/training_fulltext/manifest.json) records SHA-256 hashes. Local archival availability is not a reading-depth claim.

## Core training sources

### TE01 — SWE-Gym

- Primary: [paper](https://arxiv.org/abs/2412.21139v1), initially December 30, 2024.
- Read: agent/scaffold setup, rejection sampling, OpenHands results, outcome-verifier training, and pass@k versus best@k definitions.
- Key extraction: distinguish single-trajectory agent ability from learned selection over a sampled pool; capture teacher-generated and on-policy data separately.
- Critical question: does the verifier transfer across languages and newer generator models? The read sections do not establish that.
- Action: use as a reproducible training/verifier baseline, not a current frontier model recommendation.

### TE02 — SWE-RL

- Primary: [pinned v1](https://arxiv.org/abs/2502.18449v1), February 25, 2025.
- Read: PR curation, reference-similarity reward, training/scaffold setup, evaluation protocol and scaling sections.
- Critical correction: the paper labels a selected final patch pass@1 even though the pipeline samples many patches. Record candidate count and test-generation budget whenever citing it.
- Limitation: textual similarity rewards do not define semantic equivalence.
- Follow-up: audit training-data licenses and the cost decomposition before a reproduction project.

### TE03 — SWE-smith

- Primary: [pinned v1](https://arxiv.org/abs/2504.21798v1), April 30, 2025.
- Read: task construction, bug strategies, issue-generation ablations, main model comparison, discussion and limitations.
- Interpretation: data construction changes agent behavior; the original pipeline has a language-specific implementation boundary.
- Action: compare bug-generation families under matched training tokens and repository diversity. A direct Go/PHP port needs its own validation, not only syntax conversion.

### TE04 — R2E-Gym

- Primary: [pinned v1](https://arxiv.org/html/2504.07164v1), April 9, 2025.
- Read: training subset and trajectories, model table, execution-based/execution-free comparison, hybrid selection and ablations.
- Source discrepancy: the pinned HTML's dataset/name differs from some search-index abstract metadata. The chapter consistently uses the archived v1 figures and terminology.
- Action: treat toxic tests, low test discrimination, and superficial learned-judge cues as separate failure categories.
- Follow-up: inspect released ranking code and exact tie-breaking before reproducing the combination.

### TE05 — SWE-Dev

- Primary: [paper](https://arxiv.org/abs/2506.07636v1), June 9, 2025.
- Read: abstract and author-provided project reference. Full-text HTML acquired but detailed experiments not audited.
- Use: candidate data/test synthesis method; headline results explicitly excluded from strict budget-normalized comparisons until protocol inspection.
- Next reading: test filtering, trajectory selection and whether reported outcomes include inference-time selection.

### TE06 — Training Long-Context, Multi-Turn SWE Agents with RL

- Primary: [pinned v1](https://arxiv.org/abs/2508.03501v1), August 5, 2025.
- Read: RL loop, curriculum, long-context transition, hardware, sampling configuration, main repeated-evaluation table and observed training failures.
- Interpretation: optimization and systems choices interact. A training result cannot be attributed to “RL” alone if context and curriculum also change.
- Action: preserve rollout sampler versions and overlength-failure traces in any reproduction.
- Next reading: exact fresh-evaluation task overlap audit and training-compute totals.

### TE07 — Kimi-Dev

- Primary: [pinned v1](https://arxiv.org/abs/2509.23045v1), September 27, 2025.
- Read: skill-prior rationale, joint bug-fixer/test-writer RL setup, test-time self-play and agent-adaptation discussion.
- Interpretation: workflow and agentic systems need not be mutually exclusive; distinguish workflow selection from agent pass@1.
- Action: consider specialist skill training before whole-agent RL.
- Next reading: full compute accounting, leakage handling, and matched skill-ablation details.

### TE08 — Self-play SWE-RL

- Primary: [pinned v1](https://arxiv.org/abs/2512.18552v1), December 21, 2025.
- Read: experimental setup and evaluation protocol, limitations, unsuccessful approaches and future work.
- Interpretation: strong evidence of a research direction with a large infrastructure requirement; complete visible oracles create a transfer concern.
- Action: if pursued, add independently hidden behavioral validation and control the injected-bug distribution.
- Next reading: full reward construction and challenger/solver game analysis before any implementation.

### TE19 — HERO / Doing More with Less Tokens

- Primary: [pinned v1](https://arxiv.org/abs/2609.38885v1), September 30, 2026.
- Read: abstract, hierarchy overview, experimental configurations and main tables.
- Status: very recent preprint. No code reproduction or independent validation performed.
- Action: cite as current prior art for efficiency-aware RL; check data overlap and token/cost definitions before adopting numerical claims.
- Novelty warning: a proposed paper on rewarding shorter successful trajectories must distinguish its mechanism and evaluation from this work.

### TE20 — DeepSWE-Preview, Agentica/Together

- Primary: [author technical report](https://www.together.ai/blog/deepswe), July 2, 2025.
- Read: model/training overview and explicit pass@1, oracle pass@16 and test-time-scaling distinctions.
- Status: primary author report; not independently reproduced.
- Naming warning: this is the RL model project, not the 2026 Datacurve benchmark in TE23.
- Action: preserve this as an RL baseline/reference recipe and account for selection separately.

### TE22 — SERA

- Primary: [v3](https://arxiv.org/abs/2601.20789v3), first submitted January 28, 2026; revised May 29, 2026.
- Read: soft-verification mechanism and main overview; controlled comparisons were also checked in the primary author article TE24.
- Interpretation: synthetic workflow training merits a serious low-infrastructure baseline before expensive RL.
- Action: separate general transfer from declared repository specialization; do not interpret soft-verification acceptance as semantic correctness.
- Next reading: complete data provenance, teacher mixtures, threshold ablations and generalization to PHP/Go.

### TE24 — Ai2 Open Coding Agents article

- Primary: [author article](https://allenai.org/blog/open-coding-agents), January 27, 2026; includes later update.
- Read: data-generation mechanism, context-controlled comparisons, specialization experiment and cost/hardware qualifications.
- Important qualification: the “two GPU” discussion concerns data generation; a footnote describes a larger training cluster. Reproduction quotes require full accounting.
- Action: treat quoted costs as the authors' historical setup, not a current cloud quote or budget promise for this workspace.

## Data, multilinguality, and memory

### TE09 — SWE-rebench

- Primary: [paper](https://arxiv.org/abs/2505.20411), May 26, 2025; [author dataset announcement](https://nebius.com/blog/posts/swe-rebench-dataset).
- Read: primary abstract and announcement, not complete paper.
- Action: distinguish the large training release from dated fresh leaderboard slices. Compare task timestamps against frozen model identifiers.
- Next reading: sampling, curation attrition, and confounders behind score differences from Verified.

### TE10 — SWE-rebench V2

- Primary: [v2](https://arxiv.org/abs/2602.23866v2), February 27, 2026 initial / June 1 revision.
- Read: execution validation, issue-clarity filtering, metadata enrichment, PR expansion and limitations.
- Critical boundary: collection quality is demonstrated more directly than downstream multilingual RL gains; the latter remain an open experiment.
- Action: begin with higher-confidence issue-linked data; keep PR-generated descriptions tagged and audited separately.
- Next reading: per-language usable counts and actual licenses before building a training manifest.

### TE11 — SWE-bench Goes Live!

- Primary: [v1](https://arxiv.org/abs/2505.23419v1), May 29, 2025; [official project page](https://swe-bench-live.github.io/).
- Read: initial release description, statistics and evaluation setup. Project page's February 2026 multilingual/OS update also inspected.
- Caveat: the original paper's dataset and the evolving project release are different snapshots; exact benchmark version must be frozen.
- Action: use as a temporal-validation candidate after overlap checks, with matched scaffold and budget.

### TE12 — Multi-SWE-bench

- Primary: [v1](https://arxiv.org/abs/2504.02605v1), April 3, 2025; [NeurIPS final abstract](https://proceedings.nips.cc/paper_files/paper/2025/hash/5afa9cb1e917b898ad418216dc726fbd-Abstract-Datasets_and_Benchmarks_Track.html).
- Read: v1 overview and final-version abstract; counts differ because the final version adds Python.
- Action: record the version-specific language list and use the separate training resource appropriately. Do not assume PHP coverage.
- Next reading: final-version per-language results and annotator protocol.

### TE13 — SWE-bench Multilingual

- Primary: [official page](https://www.swebench.com/multilingual.html); page itself does not expose a clear publication date, so source register date is null.
- Read: collection, execution validation, baseline conditions, limitations and repository counts.
- Action: valuable Go/PHP external coverage; check repository overlap and add Python separately.
- Limitation: the launch analysis evaluates one model; language difficulty and repository composition remain confounded.

### TE21 — SWE-Exp

- Primary: [v1](https://arxiv.org/abs/2507.23361v1), July 31, 2025.
- Read: abstract, introduction, experience-bank rationale. Full HTML archived; detailed leakage-analysis section not yet read closely.
- Action: use as prior art and a memory baseline, without treating its headline result as evidence that arbitrary memory helps a modern agent.
- Next reading: exact experience-source split, task order, retrieval inputs, search budget and leakage controls.

## Evaluation-validity sources

### TE14 — SWE-Bench Pro

- Primary: [v2](https://arxiv.org/abs/2509.16941v2), first submitted September 21, 2025; revised November 14, 2025.
- Read: abstract and partition design; full HTML archived but detailed experiment tables not audited.
- Action: a useful external benchmark with known later criticisms; evaluate and report its exact split.
- Next reading: released prompt/test construction and later maintainer responses to validity audits.

### TE15 — OpenAI Verified audit

- Primary: [article](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/), February 23, 2026.
- Read: methods, selected-subset denominator, test/specification findings and contamination conclusion.
- Interpretation: do not extrapolate the failure-enriched audit proportion to all benchmark tasks. Provider-authored evidence is valuable but is not an independent universal verdict.
- Action: fresh evaluation plus explicit uncertainty about model training exposure.

### TE16 — OpenAI Pro audit

- Primary: [article](https://openai.com/index/separating-signal-from-noise-coding-evaluations/), July 8, 2026.
- Read: complete methodological narrative, failure categories and discussion.
- Action: update recommendations to reflect the withdrawal of the earlier Pro recommendation; include both false rejection and weak-test acceptance risks.
- Follow-up: compare independent replications and maintainer responses before making broad benchmark-quality claims.

### TE17 — Saving SWE-Bench

- Primary: [v1](https://arxiv.org/abs/2510.08996v1), October 10, 2025; primary author conference-PDF excerpt also inspected.
- Read: abstract and conference excerpt, not complete method.
- Action: robustness-to-prompt-form is a potential secondary evaluation, with care about changed information content.
- Next reading: exact transformation taxonomy, information-preservation checks and effect-size definitions.

### TE18 — Harness or Model?

- Primary: [v1](https://arxiv.org/abs/2609.11987v1), primary page dates September 8, 2026.
- Read: detailed abstract including uncertainty, exploratory subgroup finding and telemetry correction. Full HTML archived, no complete audit.
- Action: use paired same-model comparisons and preserve raw usage. Do not infer equivalence from a nonsignificant difference.
- Next reading: task/private-suite accessibility, cancellation handling, and correction history.

### TE23 — DeepSWE, Datacurve benchmark

- Primary: [v1](https://arxiv.org/abs/2607.07946v1), July 8, 2026.
- Read: primary abstract; full HTML archived but task/verifier code not audited.
- Action: candidate original-task evaluation; distinguish author-reported judge agreement from independently established correctness.
- Naming warning: unrelated to the 2025 model project TE20.
- Next reading: access/release policy, verifier adequacy and current contamination boundary after public release.

## Synthesis and next reading priorities

The most immediately useful evidence is not a single top-line percentage. It is the repeated observation that data quality, tool behavior, inference selection, and evaluation assumptions materially affect results. The proposed competition stack should therefore establish a strong fixed baseline, then improve one bottleneck at a time.

Before implementing training: audit the chosen source corpus and exact environment interface. Before implementing a learned verifier: inspect R2E-Gym/SWE-Gym ranking code and test the judge against generator/style shifts. Before claiming memory novelty: read SWE-Exp's full leakage and split protocol. Before a paper submission: re-search the exact mechanism, reproduce a recent baseline, and verify venue dates and artifact policies.

This log intentionally leaves unresolved questions visible. A downloaded PDF/HTML, an abstract, an author benchmark result, and an independently reproduced experiment are different levels of evidence.
