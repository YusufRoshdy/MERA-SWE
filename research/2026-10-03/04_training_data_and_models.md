# Training, data, model adaptation, and reusable experience

Research cutoff: **2026-10-03**. This chapter separates published evidence from our proposed engineering decisions. Source identifiers `TE01`–`TE24` resolve in [the source register](sources/training_evaluation.json); reading depth and unresolved questions are in [the reading log](reading_logs/training_evaluation.md). Papers are historical evidence, not a ranking of currently available models. No model training, paid inference, challenge execution, or reference-solution inspection was performed for this research.

## 1. Recommendation for this competition

Our strongest initial investment is a reliable, language-neutral agent using a strong available model, excellent local verification, and disciplined evaluation. **Full model RL is a research branch, not a prerequisite for a winning entry.** The public phase ends October 12 and later phases add unknown languages, according to the official competition schedule; narrow adaptation to these 49 public tasks could improve a development score while harming the actual objective. See the rules chapter for the authoritative schedule and submission constraints.

The useful training question is not “can fine-tuning improve an older 32B model?” That has been established. It is: **which learned component improves our strongest affordable baseline on unseen repositories and languages, under the same time and inference budget?** Training a verifier, a test writer, a context selector, or a routing policy may require less data and compute than retraining the whole repair agent. A failure taxonomy from unrelated development tasks should decide which component to train.

Recommended order:

1. Establish an executable baseline and collect clean, comprehensive traces on an external development set.
2. Improve prompts, tool feedback, reproduction tests, regression checks, and context management using those traces.
3. Build frozen, provenance-tracked procedural memory from external training tasks; test its transfer before considering weight updates.
4. Train a small specialist only when a measurable bottleneck and enough labeled external data exist.
5. Consider whole-agent SFT if serving an open model is affordable and its gap to the strongest API baseline is small enough to close.
6. Consider online RL or self-play only with dedicated GPU and environment infrastructure and an independent publication objective.

There are two economic objectives worth keeping separate. A competition entry may rationally use expensive inference if it buys a few additional fixes. A paper can still study a cheaper training-based approximation, provided both are clearly labeled and compared under explicit budgets.

## 2. What the evidence actually demonstrates

Scores below use the paper's own data, scaffold, model, and resource settings. They are not comparable estimates of MERA performance. `Selected@k` means a policy chose one patch after generating multiple candidates; oracle `pass@k` means at least one candidate would pass the hidden evaluator. These measure different capabilities.

| Source | Mechanism | Reported evidence and protocol | Consequence for our design |
|---|---|---|---|
| [TE01 SWE-Gym](https://arxiv.org/abs/2412.21139) | Executable real tasks; successful-trajectory SFT; learned outcome verifier | 2,438 Python tasks. Qwen2.5-Coder-32B with OpenHands rises to 20.6% single-trajectory Verified; 32.0% uses selection over 16 trajectories. | Executable traces can teach tool behavior, but the verifier headline is not the single-rollout result. |
| [TE02 SWE-RL](https://arxiv.org/abs/2502.18449) | GRPO with reference-patch similarity reward | Llama3-SWE-RL-70B reaches 41.0% Verified using 500 repair samples and 30 generated reproduction tests, selecting one final patch. | Distinguish inexpensive training rewards from semantic correctness; account for inference amplification. |
| [TE03 SWE-smith](https://arxiv.org/abs/2504.21798) | Generate bugs in executable repositories, synthesize issues, distill successful trajectories | Roughly 50k tasks/128 Python repositories; SWE-agent-LM-32B reaches 40.2% pass@1 Verified. | Data and environment scale can matter as much as the training algorithm. |
| [TE04 R2E-Gym](https://arxiv.org/html/2504.07164v1) | Commit-based task synthesis, SFT, hybrid execution and learned verification | Pinned v1: 8,135 environments; 4,578 in repository-disjoint training subset. 34.4% pass@1; 49.4% selected@16; 51.0% selected@26. | Train and evaluate selection explicitly; generated tests and learned judges have complementary errors. |
| [TE05 SWE-Dev](https://arxiv.org/abs/2506.07636) | Synthetic tests plus agent trajectory scaling | Abstract reports 23.4% for 7B and 36.6% for 32B on Verified; detailed selection accounting was not audited here. | Relevant data recipe; do not use these numbers in a budget-normalized ranking yet. |
| [TE06 Long-context multi-turn RL](https://arxiv.org/abs/2508.03501) | Outcome-reward RL with modified DAPO, longer contexts, curriculum | Qwen2.5-72B: about 20.5% after rejection fine-tuning to 39.0% after RL on Verified. Final pass@1 is averaged over repeated rollouts; fresh SWE-rebench splits also evaluated. | End-to-end RL can improve interaction, but context, curriculum, and algorithm changes must be disentangled. |
| [TE07 Kimi-Dev](https://arxiv.org/abs/2509.23045) | Train repair/test-writing skills in a structured workflow, then adapt to tools | 60.4% workflow result includes test-time self-play; agent adaptation with 5k trajectories gives 48.6% pass@1. | Structured skill learning and agentic execution can be complementary stages. |
| [TE08 Self-play SWE-RL](https://arxiv.org/abs/2512.18552) | One policy alternates bug injection and repair in executable repositories | CWM-sft 32B; gains of 10.4/7.8 points on Verified/Pro. Evaluation uses one attempt without parallel ranking. Training uses 512 H100s in the reported configuration. | Strong long-term research direction; full-scale reproduction is a major compute project. |
| [TE20 DeepSWE-Preview](https://www.together.ai/blog/deepswe) | RL-only post-training from Qwen3-32B | Author report: 42.2% pass@1 averaged over 16 runs; 59% with test-time scaling; 71% oracle pass@16. | A large candidate-oracle gap leaves room for selection research, but 59% is not the single-rollout score. |
| [TE22 SERA](https://arxiv.org/abs/2601.20789) | Soft-verified synthetic trajectories and SFT | Produces 200k+ trajectories without requiring execution tests for generation. Controlled context comparisons and repository adaptation are central. | A serious alternative to expensive RL when building a reproducible training contribution. |
| [TE19 HERO](https://arxiv.org/abs/2609.38885) | Hierarchical RL prioritizing resolution, then token efficiency | September 30, 2026 preprint; selected method/results sections inspected. Compares identical backbones and reports three seeds on Verified and Multilingual. | Efficiency-aware training is already active prior art; reproduce before relying on its newest claims. |

### Why patch-similarity rewards require care

SWE-RL's reward can be computed without bringing up a repository, but similarity to one maintainer patch is only a proxy for correctness. Multiple correct implementations can be textually different; a near-copy can still contain a critical logic error. The cheap reward is attractive for initial skill shaping, while external execution and behavior checks should determine deployment readiness. A possible research experiment is to compare lexical, AST-aware, executable, and mixed rewards at equal data and GPU budgets, testing whether each transfers across language and repository boundaries. This is our proposed experiment, not an established result.

### Why “more data” is not sufficient

SWE-smith supports several bug-generation families, including procedural mutations, LM rewrites, and reverse application of earlier PR changes. Its ablations also show that exposing fail-to-pass test details during training can change the learned workflow. R2E-Gym's analysis finds generated tests can be nondiscriminating or misleading, while execution-free verification can rely on superficial trajectory cues. These results motivate auditing *the behavior taught by the data*, not just counting examples. [TE03](https://arxiv.org/html/2504.21798v1), [TE04](https://arxiv.org/html/2504.07164v1)

Our data should therefore teach: locate before changing; distinguish a pre-existing failure from a regression; identify executable reproduction conditions; recover from tool errors; use the repository's actual API; preserve justified uncertainty; and stop after evidence supports the patch. A dataset that mainly teaches immediate editing followed by a success declaration is poorly matched to hidden regression evaluation.

## 3. Training options ranked by practicality

| Option | Required data | Main benefit | Main failure mode | Near-term priority |
|---|---|---|---|---|
| Curated prompts and procedural memory | External trajectories and reusable rules | Fast behavioral adaptation without GPU training | Retrieval injects stale or irrelevant advice | High |
| Train a success/risk classifier | Candidate patches, visible evidence, held-out labels on external tasks | Better escalation, stopping, or selection | Confidently learns dataset artifacts | Medium-high once traces exist |
| Distill test generation | Issue, repository context, independently validated probes | More useful local feedback | Incorrect tests become a false oracle | Medium-high |
| Distill localization/context selection | Search traces and independently assessed relevant context | Lower token cost, fewer missed dependencies | Training uses gold-edited files as an unavailable shortcut | Medium |
| Whole-agent rejection SFT | Successful tool trajectories with provenance | Better tool syntax and workflow | Copies teacher mistakes; loses exploration | Medium, budget-dependent |
| SERA-style soft-verified SFT | Paired synthetic edit and reconstruction trajectories | Scalable data with less execution infrastructure | Learns plausible but incorrect edit behavior | Research branch |
| Preference optimization | Matched candidates and preference labels | Can exploit both good and bad traces | Judge bias, weak negatives, reward hacking | Research branch |
| Executable-outcome RL | Thousands of sandboxed environments and repeated rollouts | Optimizes interactive task completion | High cost, sparse rewards, unstable training | Low before reliable baseline |
| Self-play bug injection and repair | Diverse clean repository snapshots | Generates a curriculum beyond mined issues | Trivial bugs, collusion, test overfitting | Longer-term paper |
| Pretraining/midtraining from software history | Very large licensed and decontaminated corpora | Broad coding and change modeling | Expensive; harder to attribute improvements | Low for this team initially |

### 3.1 Small specialist models

A verifier can receive the issue, compact patch, relevant source context, and a structured record of commands and outcomes. It should not receive reference patches or hidden-test names at inference. Useful supervised targets include externally measured final correctness, regression likelihood, confidence that the intended behavior is covered by visible evidence, and whether another diagnostic action is worth its cost.

Train the verifier on candidates from multiple generator families, not only its intended production model. Split by repository before generating train/validation examples. Include plausible wrong patches, incomplete fixes, correct noncanonical patches, and environment failures as distinct labels. Counterfactual negatives matter: adding reassuring prose to a wrong patch must not improve its score; changing a patch while preserving the trajectory's claim of success should force reevaluation. Calibrate its probabilities on an untouched external calibration split. A verifier that merely separates obviously broken and working code will look strong offline and be ineffective among the best candidates.

For a test-writing specialist, train on whether a proposed test is executable and whether its expectation follows from the issue and public code contract. A test that distinguishes correct from incorrect patches is more useful than one that only increases line coverage. For training tasks only, a curator can use hidden labels to assess probe quality; the production solver must never see those training-evaluation internals for a challenge task.

For localization, label usefulness by subsequent repair outcomes or a reviewed dependency slice as well as gold-changed files. A file can be essential to understand an invariant yet never be edited by the maintainer. Include irrelevant files as negatives and intentionally noisy contexts, or the model may learn that everything presented must be changed.

### 3.2 Whole-agent SFT

An initial clean experiment should hold the base model, inference scaffold, context cap, tools, decoding settings, and token/time limits fixed. Compare no fine-tuning, generic tool-use SFT, repair SFT, and language-balanced repair SFT. The control data should have similar token counts and trajectory lengths. Otherwise an apparent repair-learning benefit may come from learning the interface alone.

Keep complete failed traces for analysis even when successful-only SFT discards them. Distill short and long successful traces deliberately, rather than accepting a natural bias toward easy tasks. Teach recovery from an invalid command, unavailable dependency, malformed edit, missing test, and misleading failure. Do not manufacture a rationale after observing the gold patch and present it as a genuine search trace.

Avoid assuming that a low-rank adapter preserves long-context reliability or that quantized serving preserves the trained model's ranking. These are empirical questions. Check edit validity, tool calling, context handling, and output truncation under the actual deployed configuration.

### 3.3 Preference optimization and process supervision

These are candidate approaches, not proven MERA improvements. DPO-like optimization is operationally simpler than online RL when preference pairs already exist, but the preferences need a sound basis. A patch that passes more *generated* tests is not automatically the better patch. Use external task outcomes, independent semantic review, and counterexamples to label preferences. Keep ambiguous pairs out or attach uncertainty.

Process rewards could recognize a valid reproducer, a successful build, an evidence-backed localization, or a regression avoided. The reward should not simply count tool calls, tests, or lines changed: an agent can optimize those without solving the issue. A useful process reward should survive a counterfactual audit asking whether it would still score the same if the patch were incorrect.

### 3.4 End-to-end RL

The important engineering work includes deterministic reset, cached environments, asynchronous rollouts, exact tool semantics, sparse-reward handling, and stable policy/serving configurations. Long-context multi-turn RL reports that changes in rollout sampling parameters could destabilize training, and discarding overlong looping trajectories can remove the very negative examples needed to discourage loops. [TE06](https://arxiv.org/html/2508.03501v1)

For our first RL study, avoid changing all of these simultaneously. Start with a base model that already edits and invokes tools reliably. Use a fixed repository-disjoint curriculum, measure failure categories, and keep a mixture of easy, intermediate, and difficult tasks. Maintain a held-out validation pool rather than refreshing the curriculum based on challenge performance. Record GPU-hours, CPU-hours, failed environment starts, test latency, rejected rollouts, and useful tokens per update. Cost per verified improvement is a more informative research outcome than steps trained.

### 3.5 Self-play

Self-play is attractive when real issues are scarce in a target language. However, adversarial bug generation needs constraints: the baseline must work; the bug must introduce a meaningful defect; the repair must satisfy the issue specification; and the generator must not hide clues, encode the solution in test names, or create arbitrary impossible tasks. Our proposed variation keeps public specifications and private validation separate, with a third party auditing a sample of generated tasks.

The SSR authors explicitly discuss the absence of hidden oracles and unsuccessful experiments in issue synthesis and repository specialization. Its reported gains should not be taken as evidence that merely training on the challenge repositories is beneficial. [TE08](https://arxiv.org/html/2512.18552v1)

## 4. Data acquisition and contamination boundaries

### 4.1 Useful existing resources

| Resource | Appropriate use | Coverage and caveat |
|---|---|---|
| SWE-Gym | Training workflow and small reproducible studies | Python; strong historical baseline, limited target-language coverage |
| SWE-smith | Synthetic bug generation and trajectory learning | Original paper is Python-centric; freeze exact later releases before assuming language support |
| R2E-Gym | Executable training and verifier studies | Use its repository-disjoint subset where applicable; inspect overlap with every chosen test suite |
| [SWE-rebench](https://arxiv.org/abs/2505.20411) | Broad real-task training and fresh evaluation | Original release: 21k+ Python tasks; the training corpus is not itself a contamination-free held-out benchmark [TE09] |
| [SWE-rebench V2](https://arxiv.org/abs/2602.23866) | Multilingual training, including lower-resource ecosystems | 32,079 issue-linked tasks, 20 languages, 3,617 repositories; 120k+ additional PR-derived tasks have different confidence and leakage properties [TE10] |
| [Multi-SWE-bench / Multi-SWE-RL](https://arxiv.org/abs/2504.02605) | Multilingual transfer experiments and separate training collection | Version matters: original paper has 1,632 tasks/7 languages; NeurIPS version reports 2,132/8 including Python. PHP is not in that final eight-language list [TE12] |
| [SERA data](https://arxiv.org/abs/2601.20789) | Controlled SFT and specialization comparisons | Soft verification is a data-generation proxy, not a semantic oracle [TE22] |

SWE-rebench V2 is particularly relevant because it makes multilingual executable data less scarce. Its paper does **not** demonstrate an end-to-end multilingual RL improvement; it validates collection and task-quality properties. It also reports solution-information leakage in a diagnostic subset of its PR-derived descriptions. Treat the issue-linked and PR-derived collections separately, and filter with provenance rather than assuming every public sample is interchangeable. [TE10](https://arxiv.org/html/2602.23866v2)

### 4.2 The contamination ledger

For every item, store: dataset and revision; repository URL and canonical identity; fork lineage; base and fix commit identifiers when available to the independent curator; issue/PR IDs; time of publication and collection; language; license; task origin; whether the description was synthesized from a patch; teacher model/version; environment digest; generation seed; and intended split.

Make disjointness decisions **before** accessing or generating detailed solution traces. Exclude challenge repositories from training and external calibration for the strongest clean-transfer claim. Repository overlap can be studied separately as a declared adaptation condition, but it must not be silently mixed into the transfer result. At minimum, exclude exact issues, PRs, commits, copied patches, renamed forks, and near-duplicate bug instances. String matching alone will miss backports and mirrored repositories.

Use three datasets with distinct rights of access:

1. **Training:** curators may inspect ground truth and tests for unrelated tasks; the agent sees only its permitted observation view.
2. **Development/calibration:** results guide design, so this split is not final evidence of generalization. Train/calibration repositories should be separate when calibrating a learned verifier.
3. **Final research evaluation:** freeze configuration, prompts, weights, memory and data before running. No per-task repairs to the method after observing these outcomes.

The competition's public phase permits debugging, but scientific reporting must still disclose how often public scores influenced choices. A public score can be a valid competition-development result and a weak generalization estimate at the same time. The paper's main claims should be supported by external untouched tasks and the later private challenge phases.

### 4.3 Language balance and unknown-language transfer

The 18/16/15 Go/Python/PHP public distribution gives each language substantial importance. Yet subsequent hidden phases add languages. Use per-language development metrics and a language-neutral controller. Toolchain adapters should expose a common contract: discover build/test commands from allowed repository files, run a targeted check, run regression checks, parse outcomes, and report uncertainty. Do not hard-code hidden task details into these adapters.

For training, compare proportional sampling, uniform-language sampling, and a capped inverse-frequency mixture. Use repository caps so one large library cannot dominate a language. Include both semantic bug patterns and language-specific hazards: type/zero-value behavior and concurrency in Go; dynamic dispatch and exceptions in Python; nullability, coercion, framework conventions, and runtime-version behavior in PHP. These categories are proposed curricula, not diagnoses of the challenge instances.

Cross-language transfer must be measured, not inferred from a multilingual tokenizer. A concrete study trains on two languages and tests on the third, then trains on all three and tests on external languages. Rotate the held-out language. Disentangle language novelty from repository and bug-type novelty by reporting both where sample sizes permit. Include a pretrained baseline because supervised adaptation could improve one language and damage another.

Avoid choosing only source repositories whose APIs appear familiar or whose tests are easy to run. Record rejection reasons during data curation; otherwise the resulting “multilingual” claim could really describe only simple single-container libraries.

## 5. Experience memory without weight updates

[SWE-Exp](https://arxiv.org/abs/2507.23361) studies extracting reusable comprehension and modification experience from successful and failed repair trajectories, reporting 41.6% selected final resolution on Verified with an experience-augmented system. Its memory and search setup is not equivalent to adding a short prompt to a modern frontier agent. [TE21]

Our proposed memory has three levels:

| Level | Example contents | Lifecycle |
|---|---|---|
| General procedure | Establish baseline before interpreting failure; verify boundary cases implied by the issue | Reviewed, versioned, external-training-only |
| Language/toolchain | How to interpret a compiler or test-runner error; conventions for focused test invocation | Version-tagged; retrieved by detected environment |
| Repository-local working state | Files inspected, hypotheses ruled out, exact command outcomes, current patch status | Created inside the current permitted attempt; discarded/reset between tasks unless rules permit persistence |

Keep each record short, scoped, and falsifiable. Include a provenance ID, applicability condition, action, rationale, counterexample, verification date, and confidence. Retrieve only a few records and allow the agent to reject them. Do not save a challenge-specific patch, hidden-test name, or private scoring clue into reusable memory. Do not let task order silently influence reported performance: evaluate frozen memory for the main experiment; evaluate online accumulation only as a separate protocol with randomized order and no hidden-score feedback.

A useful ablation compares no memory, equal-length generic advice, retrieved external experience, shuffled experience, and repository-specific experience. The shuffled condition tests whether extra tokens or ritual alone explain the benefit. Measuring retrieval precision is useful, but final repair quality and avoidable-regression rate are the actual outcomes.

## 6. Combining training and inference

| Combination | Hypothesis | Required comparison | Decision rule |
|---|---|---|---|
| Strong general model + learned test writer | Specialist finds counterexamples the repair model misses | Same repair model, equal total budget, generic test prompt control | Keep only if untouched-task gains exceed test toxicity and latency |
| Cheap repair model + strong reviewer | Review recovers most quality at lower cost | Strong model alone at equal cost; cheap model alone | Useful if calibrated review routes difficult cases effectively |
| SFT repair + generated tests + learned verifier | Data improves search and ranking jointly | Factorial ablation of all three components | Require evidence that ranking gains persist beyond generator-specific artifacts |
| Language-neutral agent + language-balanced adapter | Better tool behavior transfers across ecosystems | Generic adapter and no adapter | Require no material unknown-language regression |
| External memory + strong baseline | Reuses procedures without training | Equal-length and shuffled-memory controls | Keep only with positive transfer and low irrelevant-retrieval rate |
| RL repair + success-preserving compression | Uses the time window more productively | Same context cap, tool outputs, total billed tokens | Optimize solved tasks at a given budget, not raw token reduction |
| Self-play data + SFT first, RL later | Cheap synthetic curriculum captures much of RL benefit | Same generated data and base model | Advance to RL only when SFT saturation is established |

Internal candidate generation remains subject to the organizers' interpretation of one attempt. Until clarified, design the default around one continuous run producing one patch, with iterative local debugging. Research on external datasets can still study selection, but should not assume that multiple complete independent solvers are automatically permitted inside a competition attempt.

## 7. Concrete training experiment plan

### Phase A: establish whether training is necessary

Use approximately 30–60 external development tasks, balanced by language and repository, to debug the harness and classify failures. Do not use this small set for a publication effect claim. Save every command, model response, patch checkpoint, token count, and observed environment failure. The root roadmap specifies the initial model experiment; this chapter does not override that order.

Advance to training only if a recurring learnable bottleneck is evident. Examples: malformed edits despite correct diagnosis; failure to run a valid reproducer; inability to interpret a recurring tool error; poor ranking among plausible candidates; unnecessary context accumulation. If most failures are deep reasoning errors and a stronger model fixes them cheaply, whole-agent training may not be the best competition investment.

### Phase B: build one specialist

Select one target, preferably test quality or verification. Collect several hundred to a few thousand external training examples depending on label diversity, then inspect a stratified sample manually. Create repository-disjoint train, calibration, and evaluation splits before model fitting. Start with a simple nontrained baseline such as a deterministic evidence score and a prompted judge. This prevents attributing all improvement to fine-tuning when ordinary evidence features suffice.

Fit at least two random seeds for screening; use three or more in the final research experiment if feasible. Track calibration, false-positive rate among plausible patches, robustness to changed generators, and final end-to-end repair gain. Do not accept a specialist based solely on classification accuracy when classes are imbalanced.

### Phase C: escalate selectively

For whole-agent SFT, compare a carefully filtered small corpus to a larger mixed corpus. Measure whether language balance or repository diversity matters more than trajectory count. For RL, reuse the clean environment pool and keep exact observation boundaries fixed. An experiment that changes task data, model capacity, context, scaffold, and inference budget together may produce a stronger system but will not identify why it improved.

### Stop/go gates

- **Go:** the learned component improves external end-to-end success or cost at fixed success, survives repository-disjoint evaluation, and has a reproducible deployment configuration.
- **Hold:** training loss improves but actual repair does not, gains vanish on a new generator/language, or calibration is unstable.
- **Stop for the competition:** infrastructure consumes the remaining preparation window, improvement depends on questionable overlap, or an off-the-shelf model gives better results within the available budget.

## 8. Promising research prospects and novelty risks

1. **Learning which evidence to obtain next.** Given a partial repair, choose between reproduction, regression, type checking, a targeted counterexample, or another code read. Optimize expected improvement per second under heterogeneous language runtimes. Novelty must lie in the evidence policy and its demonstrated transfer, not merely in calling more tools.
2. **Verifier transfer under language shift.** Train a verifier on external languages/repositories and measure whether confidence remains calibrated on unseen ecosystems. Include generated-test toxicity, same-generator bias, and incorrect but stylistically polished trajectories.
3. **Training with public/private verification separation.** Compare soft verification, visible execution feedback, and independently hidden behavioral tests during learning. Study when models learn test gaming versus transferable repair skills. Evaluation tests remain inaccessible to the deployed solver.
4. **Repository-diverse versus repository-specialized data.** Test whether specialization gains survive temporal and issue-type separation. SERA and SSR already investigate aspects of specialization; “fine-tune on a repo” alone is insufficient novelty.
5. **Procedural memory versus weight adaptation.** Match acquisition cost and inference budget, then measure transfer, forgetting, and maintenance cost. Memory retrieval plus a new name is insufficient; causal controls and failure analysis are needed.
6. **Efficiency objectives that preserve correctness.** HERO is very recent prior art. A useful advance would demonstrate stable policy selection across runtime-expensive PHP/Go tasks and unknown languages, with actual billed cost and wall time rather than token count alone.
7. **Multilingual synthetic data quality.** Compare mutation realism, issue specificity, test discriminability, and downstream transfer. Merely releasing more tasks is less compelling unless quality and representativeness are audited.

None of these claims novelty by assertion. Before submitting a paper, repeat the literature search around the exact chosen mechanism and compare against the strongest contemporaneous baseline. The competition gives an application and stress test; a publishable result needs a clear research question, controls, and evidence beyond tuning 49 public instances.
