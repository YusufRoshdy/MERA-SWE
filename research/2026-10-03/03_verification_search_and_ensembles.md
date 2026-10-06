# Verification, inference-time search, test generation, and ensembles

**Research cutoff: 2026-10-03. Status: research and proposed design; no model experiments performed.**

The strongest practical starting point is one capable solver with a disciplined evidence loop: establish the relevant behavior, change the smallest sufficient production surface, check the change against repository contracts, and spend remaining time on the most informative validation action. A large committee or mandatory pile of generated tests is not yet justified. If organizers permit multiple internal candidate trajectories within one attempt, add a small, diverse candidate portfolio with a trustworthy selector before considering large search trees.

The most attractive paper direction is **how to allocate verification effort when agent-generated tests are unreliable, execution is expensive, and languages change**. This combines an immediate competition need with a measurable question. Adding familiar agent roles alone is unlikely to be a compelling contribution.

## 1. Reading this chapter correctly

- **Evidence** means a claim reported by a checked primary source. It is not an independently reproduced result.
- **Inference** means a conclusion drawn for this challenge from multiple sources or its documented constraints.
- **Proposal/hypothesis** means an original design or experiment to be tested. No proposed method is claimed to work already.
- **Conditional search** means any candidate pool, tree branching, separate solver attempt, best-of-K selection, or ensemble. Its challenge use requires explicit organizer clarification about what counts as one attempt. Setting Harbor `--n-attempts 1` does not establish that an internal multi-attempt algorithm complies.

The conservative competition path retains **one evolving production patch and one recorded trajectory**. Sequential inspection, code revision, and ordinary testing belong to that working process. Do not assume that restarting the agent, resetting the repository to seek a fresh solution, retaining competing complete patches, or sending the task to independent solvers is authorized by the one-attempt rule. Even a reviewer role should be implemented as a stage within the same controller until multi-agent semantics are clarified.

The root research report owns authoritative competition dates, rules, and stage distinctions. The public development stage and private scored stages need different experiment policies. An open debugging phase does not eliminate the need for a frozen, documented scoring policy. The announced later stages introduce additional languages, so a Python-only verifier is a strategic weakness.

Nothing in this chapter authorizes gold-patch inspection, reading challenge evaluation tests, obtaining task-specific upstream fixes, changing existing tests, or using evaluation rewards as agent feedback. Source papers that use reference patches for offline evaluation do not provide an exception.

## 2. Evidence map and what it actually supports

The detailed [reading log](reading_logs/verification.md) provides checked versions, exact numbers, denominators, costs, and limitations. The [source catalog](sources/verification.json) is machine-readable. Sixteen paper families and one official protocol source were inspected; this is a substantial targeted review, not an exhaustive systematic review of every 2026 paper.

| Family | Primary evidence | Useful ingredient | Why it does not directly settle MERA design |
|---|---|---|---|
| Structured repair | [Agentless, V01](https://arxiv.org/abs/2407.01489v2) | Localization, reproduction/regression validation, normalized voting | Generates many patches and tests; Python assumptions |
| Joint code/test scaling | [CodeMonkeys, V02](https://arxiv.org/abs/2501.14723v2) | Separate test, edit, and selection stages; execution evidence | Multi-trajectory protocol; imperfect tests; shared localization |
| Tree search | [SWE-Search, V03](https://arxiv.org/abs/2410.20285v6) | Critique with state context; recovery from premature stopping | Extra compute, uncertain value estimates, conditional legality |
| Reproduction evaluation | [SWT-Bench, V04](https://arxiv.org/abs/2406.12952v3) | Distinguish valid reproductions, coverage, and patch acceptance | Python; offline reference-patch metrics |
| Controlled reproducer | [AEGIS, V05](https://arxiv.org/abs/2411.18015v1) | Structured context and failure-aware state transitions | Script-mode protocol; restarts need separate rule analysis |
| Active discrimination | [S*, V06](https://arxiv.org/abs/2502.14382v1) | Generate inputs that resolve uncertainty | Standalone programming problems; candidate selection conditional |
| Sampling theory | [Large Language Monkeys, V07](https://arxiv.org/abs/2407.21787v3) | Measure oracle coverage separately from selected accuracy | Correct candidate recognition is not free |
| Contextual review | [Agentic Rubrics, V08](https://arxiv.org/abs/2601.04171v1) | Repository-grounded, inspectable correctness criteria | Strong expert/judge models; Best@16 protocol |
| Testing counterevidence | [Rethinking tests, V09](https://arxiv.org/abs/2602.07900v2) | Test-writing volume and information value are different | Prompt interventions are scaffold/model dependent |
| Behavioral diversity | [DiffCodeGen, V10](https://arxiv.org/abs/2605.20473v1) | Fuzzed-input behavior clustering | Valid drivers and wrong-majority risk; no MERA evidence |
| Internal model signals | [RISA, V11](https://arxiv.org/abs/2608.22191v1) | Routing-based diversity/arbitration | Model internals and many samples; grading conventions matter |
| Multilingual validation | [SWE-rebench V2, V12](https://arxiv.org/abs/2602.23866v2) | External executable tasks beyond Python | Quality filtering and environment costs remain |
| Test-first planning | [Otter, V13](https://arxiv.org/abs/2502.05368v2) | Test localization, planning, import repair | Precision gains can conceal severe recall loss |
| Critic-driven test repair | [e-Otter++, V14](https://arxiv.org/abs/2508.06365v3) | Determine whether failure matches the reported issue | Test/patch co-selection can share mistakes |
| Semantic test review | [ReProAgent, V15](https://arxiv.org/abs/2607.09123v1) | Assertion planning and execution-path analysis | Limited languages; changing evaluation denominators |
| Learned repair + selection | [SWE-RL, V16](https://arxiv.org/abs/2502.18449v2) | Multiple reproduction tests in Agentless Mini | Heavy training; headline uses 500 patches per issue |
| Evaluation integrity | [SWE-Bench Pro V2, V17](https://labs.scale.com/leaderboard/swe_bench_pro_public_v2) | Clean replay and task validation | Another benchmark's protocol; cannot modify MERA grading |

**Inference:** These studies favor an evidence-centered controller, but do not prove that more generated tests, more agents, or more samples improve challenge pass@1. The intervention evidence in V09 and the targeted generation evidence in V13–V15 are compatible: increasing the quantity of ordinary test files is a different intervention from improving the quality and timing of a particular diagnostic oracle.

## 3. Separate the three bottlenecks

A system can fail because it never generates a correct repair, because it generates one but fails to recognize it, or because its correct repair is not preserved and submitted. These require different interventions.

For **conditional search**, define:

- `coverage(K)`: fraction of tasks with at least one accepted candidate among K under a specified offline evaluator; available only in external offline experiments.
- `selected(K)`: fraction accepted by that same evaluator for the candidate selected without hidden-test access.
- `selection efficiency = selected(K) / coverage(K)` when coverage is nonzero.
- `selection loss = coverage(K) - selected(K)`.
- `repair-to-artifact loss`: tasks where the intended final working tree and exported/replayed diff disagree in functional outcome.

With the same acceptance definition and a selector constrained to the candidate pool, selected success equals coverage multiplied by the probability of selecting an accepted candidate given that one exists. This does not assume candidate independence. If semantic correctness is independently adjudicated, calculate a separate semantic coverage/selection pair; do not mix semantic coverage with test-based selected success. The familiar `1-(1-p)^K` expression assumes equal independent success probabilities and is usually an optimistic mental model for correlated repository trajectories.

**Proposal:** In external experiments, archive the candidate pool once and evaluate multiple selectors on the identical pool. Otherwise a selector improvement can be confounded with different candidate quality. For the conservative one-trajectory path, replace candidate-pool metrics with progress checkpoints: first issue-relevant diagnosis, first plausible repair, first successful relevant check, first detected regression, and final diff preservation.

**Decision rule:** If coverage is already high and selection loss dominates, improve evidence/selection. If coverage is low, improve localization and repair capability first. If failures are environment or export failures, fix execution reliability before spending on additional model reasoning.

## 4. Recommended conservative implementation

This is a proposed state machine, not an existing implementation or measured winner.

```mermaid
flowchart TD
    A[Issue and repository snapshot] --> B[Extract behavior claims and locate context]
    B --> C[Run smallest baseline diagnostic]
    C --> D{Observation valid?}
    D -->|Environment or script fault| E[Repair diagnostic setup]
    E --> C
    D -->|Behavior understood| F[Edit current production patch]
    F --> G[Check relevant behavior and regression risk]
    G --> H[Review evidence and remaining uncertainty]
    H -->|Specific unresolved cause| B
    H -->|Action justified by remaining budget| F
    H -->|Ready or budget reserve reached| I[Inspect final diff and preserve artifacts]
```

### 4.1 Issue claims before test code

Produce a small structured ledger:

| Field | Example form, without challenge-specific content |
|---|---|
| Trigger | An empty collection reaches a documented API |
| Observed failure | The API raises an unexpected exception |
| Intended behavior | The issue explicitly requests an empty result |
| Preserved behavior | Nonempty inputs continue to use existing semantics |
| Relevant contracts | API docs, type definitions, call sites, neighboring tests |
| Confidence/provenance | Explicit issue sentence, repository evidence, or inference |
| Open ambiguity | Whether malformed inputs should raise or return a sentinel |

The important separation is between **stated requirements**, **repository-supported deductions**, and **guesses**. A test generated from a guess must not become a hard correctness gate merely because it has executable syntax.

**Proposal:** Preserve the issue's original text and cite source paths/line spans for each inferred contract. Keep the ledger concise enough to survive context compression. Record assumptions that later evidence overturns; otherwise a compacted context can preserve an obsolete interpretation.

### 4.2 Baseline and environment diagnosis

Before interpreting an error as the bug, establish whether the relevant code can load/build and whether a small existing test can run. Distinguish:

1. Missing or mismatched dependencies/toolchain.
2. Test collection, fixture, import, or discovery failure.
3. A valid execution exposing the reported behavior.
4. A different product failure.
5. Timeout or nondeterminism.
6. Insufficient evidence to classify.

Do not force every event into “pass” or “fail.” A broken test environment supplies almost no information about patch correctness. Repeatedly changing production code to fix a fixture error is a predictable waste of the one-hour agent budget.

**Proposal:** Use repository-owned setup files and ordinary documentation to discover test commands; do not read challenge grader configuration. Do not modify dependency files merely to make an exploratory script work. Preserve tool versions and command return codes. If setup is unusually expensive, compare its expected value against a static contract review or a smaller isolated probe.

### 4.3 Minimal diagnostic probe

Start with the issue's own reproduction when present. Otherwise create the smallest standalone diagnostic script or additive artifact allowed by the rules. Do not edit, delete, weaken, or rewrite existing tests. Keep temporary diagnostic files from accidentally becoming part of the final production diff; removal of agent-created scratch artifacts must never remove pre-existing repository files.

A probe should return a structured result such as:

```json
{
  "probe_id": "local-001",
  "code_state_hash": "sha256-of-tested-state",
  "oracle_basis": "explicit-issue-requirement",
  "status": "BUG_PRESENT",
  "classification": "behavior-mismatch",
  "observed": "structured observation",
  "expected": "documented expected behavior",
  "runtime_ms": 840,
  "deterministic_recheck": true
}
```

Other statuses include `BUG_ABSENT`, `INVALID_PROBE`, `ENVIRONMENT_FAILURE`, `TIMEOUT`, and `INCONCLUSIVE`. A timeout is not automatically proof of a performance bug. An expected-error test needs to distinguish the expected exception from a setup crash. Printed observations are useful diagnostics, but an assertion based on a documented contract provides stronger reusable evidence.

**Evidence link:** Issue-linked failure inspection is central to AEGIS and e-Otter++; this proposal adds an explicit evidence provenance record for audit and later causal analysis. [V05](https://arxiv.org/abs/2411.18015v1), [V14](https://arxiv.org/abs/2508.06365v3).

### 4.4 Freeze what the test is supposed to mean

The repairer must not silently weaken a generated assertion until its current patch passes. Conversely, an incorrect generated assertion must not be treated as sacred. Use a two-stage correction policy:

- If the probe is malformed, repair the probe and record the reason.
- If an expected value changes, attach new issue or repository evidence explaining the semantic correction.
- Re-evaluate the corrected probe against the original observed behavior when feasible within the same attempt, without invoking any gold solution.
- Record versions of both the probe and production code. A pass on an obsolete patch is not evidence about the final diff.

**Proposal:** Let a contract-review stage see the issue, relevant original code, and probe before it sees the proposed repair. This reduces anchoring to the repairer's implementation. It need not be a separate autonomous agent. If multi-agent review is authorized, the same information boundary can be retained across roles.

### 4.5 Regression strategy under resource limits

Run checks in increasing cost order, guided by the changed behavior:

1. Parse/build/type checks that are already available and relevant.
2. A valid issue-specific probe.
3. Existing tests in the touched module/package.
4. Tests for callers, public interfaces, serialization, boundary values, or compatibility affected by the patch.
5. A broader suite if time and resources justify it.

This is an ordering policy, not permission to disable tests or change evaluation semantics. A new failure of an existing baseline-passing test is strong negative evidence. A pre-existing failure should be logged rather than attributed automatically to the repair. If fixing the issue legitimately changes behavior encoded by an old test, the agent should recognize and explain the conflict without rewriting that test or assuming the hidden grader will accept the conflict.

**Proposal:** Define language adapters for command discovery and result parsing; share the controller and evidence schema. Python, Go, and PHP adapters should use their repository's native conventions. Additional languages should require adapter implementation and validation, not a redesigned reasoning pipeline. Avoid assuming pytest-style collection, editable installation, or Python AST normalization across ecosystems.

### 4.6 Final contract review and artifact audit

Before stopping, review the current diff against a short repository-grounded checklist:

- Does the trigger now follow the intended execution path?
- Are adjacent valid inputs and public interfaces preserved?
- Does every changed production line have a reason?
- Are there broad exception catches, silent defaults, global state changes, or special cases unsupported by the specification?
- Were any existing tests, runner files, configuration, or environment state changed in ways unrelated to a real product fix?
- Does the final diff contain the code state actually tested?

A finding should include a concrete path, behavior, and supporting evidence, not an uncalibrated confidence adjective. A rubric can guide inspection; it cannot replace execution evidence or establish a hidden-test pass. [Agentic Rubrics, V08](https://arxiv.org/abs/2601.04171v1).

Reserve time for final diff inspection and artifact preservation. Harbor's collection mechanism is part of the supplied harness; keep it intact. On external development tasks, independently replay the exported diff on a clean snapshot to catch reliance on caches, untracked environment changes, or unintended working-tree state. That practice is motivated by the broader clean-regrading issue documented in [V17](https://labs.scale.com/leaderboard/swe_bench_pro_public_v2), not by permission to alter MERA's grader.

## 5. Adaptive compute within one evolving trajectory

**Proposal:** Treat each potential next action as a trade-off between expected useful information, likelihood of changing the repair decision, and execution cost. An informal action utility is:

`U(action) = expected increase in final resolution probability - time penalty - inference-cost penalty - execution-risk penalty`.

The quantities are unknown initially. Start with a transparent heuristic controller; learning a policy is a later experiment. Do not present the heuristic score as a calibrated probability.

| Current uncertainty | First useful next action | Reason to stop repeating it |
|---|---|---|
| Failure cannot be reproduced | Inspect fixture/API invocation and issue assumptions | Same setup error with no new context |
| Two plausible root causes | Run a probe whose observations differ by cause | Probe cannot distinguish the hypotheses |
| Repair passes a narrow example | Check one neighboring boundary or affected caller | Repeated examples exercise identical behavior |
| Broad code change | Inspect dependency/call graph and targeted regressions | Broad suite costs more than remaining reserve |
| Agent loops through the same files | Summarize falsified hypotheses; require new evidence | No new evidence or feasible action remains |
| Tests unavailable | Trace concrete contracts and run available static checks | Review becomes stylistic speculation |
| Patch already strongly supported | Final audit and stop | Additional activity risks regressions without clear information gain |

A provisional budget can reserve roughly 10–15% of agent time for final checks and patch preservation. This is an engineering starting point, not an empirically optimal fraction. Tune on external tasks with realistic wall-clock caps. Cost should include input/output/cache tokens, inference latency, CPU time, memory pressure, setup latency, and invalid-command retries.

Use a **stagnation signal** based on repeated commands, repeated file windows, unchanged patch hashes, repeated error signatures, and no reduction in documented uncertainty. The response is a context review or a changed diagnostic question within the same trajectory. An automatic restart into another solver is conditional search, not an innocuous logging fix.

The existing limits of two CPU cores and 4 GB per task make unconstrained process-level parallelism risky. Multiple test processes can amplify memory pressure or slow each other. AMD64 emulation on the current Mac can change the cost profile; measure later on the intended scoring hardware rather than treating local elapsed time as a model-capability metric.

## 6. Conditional candidate generation and selection

**Everything in this section requires organizer approval for internal candidate search.** It is immediately suitable as an external research comparison when benchmark rules permit it. Do not implement it as a loophole around one attempt per task.

### 6.1 Small portfolios before large trees

Begin with K in a small range such as 2–4, chosen only after budget-controlled external evidence. Diversity should target meaningful uncertainty, not just temperature:

- Different root-cause hypotheses supported by the same issue.
- Different localization routes or independent read-only context summaries.
- A direct minimal repair versus an interface-preserving general repair.
- Different model families where permitted, with explicit model/cost accounting.
- Different valid reproduction inputs or caller perspectives.

Avoid diversity prompts that change the specification. An “alternative interpretation” unsupported by the issue may merely manufacture wrong candidates. Sharing a repository summary saves cost but can correlate localization errors; independently verify key files before forcing all candidates into the same context.

Track semantic diversity with changed-symbol sets, behavior on valid probes, contract coverage, and error types. Raw edit distance and patch length are weak proxies. The same incorrect patch written differently is not useful diversity; a correct minority implementation must not be rejected merely because it is unusual.

### 6.2 Evidence matrix, not blind majority

For approved candidates `P1...PK` and independently justified probes `T1...TM`, record an execution matrix with statuses, not just booleans. Run each probe on the original snapshot where appropriate. Record setup errors and timeouts separately. Reuse artifacts only when their code-state and environment hashes match.

Do not assume that “fails before, passes after” proves correctness: a weak candidate and a weak test can agree on the same mistaken interpretation. Include existing regressions and issue-grounded contracts as independent signals. Avoid double-counting duplicated tests or multiple formulations of the same assertion as separate votes.

**Proposal:** Shortlist with reliable execution evidence, then inspect unresolved semantic differences. Ask for a new probe only when it can distinguish surviving hypotheses and has a defensible oracle. This transfers the informative-input idea from S*; whether it improves repository repair remains an experiment. [V06](https://arxiv.org/abs/2502.14382v1).

### 6.3 Selection hierarchy

Prefer a transparent hierarchy over arbitrary weighted sums:

1. Reject malformed/unapplicable artifacts and clear rule violations.
2. Treat valid build failures and new genuine regressions as strong negative evidence.
3. Evaluate explicit issue requirements and repository contracts.
4. Incorporate generated-probe results weighted by oracle validity and independence.
5. Resolve remaining uncertainty through targeted execution or grounded review.
6. Use patch simplicity as a tie-breaker, never as proof of correctness.

Do not let a large number of low-confidence generated tests outweigh one clear regression. Do not hard-reject a patch on an unvalidated expected output. A learned selector, if used, needs project-disjoint calibration and error analysis; optimize selected resolution, not ranking AUC alone.

### 6.4 Where full MCTS might help

Tree search may be worthwhile when errors arise from recoverable localization/planning decisions, intermediate states can be restored faithfully, and feedback identifies which decision to revisit. It is less promising when runtime is dominated by environment setup, the value model is poorly calibrated, or the solver already has a strong self-correction loop.

The state must include code, relevant filesystem artifacts, test versions, environment assumptions, and the evidence ledger. A Git diff alone does not restore mutable databases, generated files, or process state. Progressive widening, duplicate-state detection, and bounded depth are possible implementation choices; they are hypotheses requiring comparison with equal-cost sequential iteration and independent sampling. The earlier SWE-Search results do not make MCTS the default winner. [V03](https://arxiv.org/abs/2410.20285v6).

### 6.5 Role-specialized agents and model committees

If authorized, a useful division is investigator, repairer, and verifier. Each should own a distinct information product, with one orchestrator controlling the canonical repository state. Avoid multiple agents concurrently mutating the same checkout. A verifier should not merely restate the repairer's explanation; require independent evidence and blind it to unnecessary persuasion.

Compare a same-model role sequence, independent-context same-model reviewers, and heterogeneous reviewers. Different model names do not guarantee independent errors. A stronger judge may outperform a weaker one because of capability rather than the proposed orchestration. Charge the judge's full cost and compare to a stronger single solver using the same budget.

Textual debate is useful only if it surfaces falsifiable claims. Long adversarial speeches can create cost without additional information. Preserve the debate's proposed diagnostic or violated contract, not its rhetorical confidence.

## 7. Verification techniques worth combining

All entries below are **proposals**, not experimentally validated MERA improvements. Candidate-specific variants inherit the conditional-search restriction.

| Technique | Good fit | Essential control | Main failure mode |
|---|---|---|---|
| Issue-derived reproduction | Explicit trigger and expected behavior | Valid original-state execution | Test encodes the model's guess |
| Existing regression slice | Localized module/interface change | Baseline result and immutable existing tests | Wrong test selection misses impact |
| Boundary-value probes | Empty/null/zero/max/encoding behavior | Input validity from contracts | Arbitrary edge cases distract from task |
| Metamorphic relation | An invariant is justified but exact outputs are hard | Relation independently supported | Invented invariant excludes valid behavior |
| Differential diagnostic | Two plausible semantics or implementations | Trusted comparison basis; allowed candidate mode | Both implementations share a bug |
| Mutation sanity check | Need to test whether a probe detects a specific fault | Tiny external-development mutations only initially | Weak mutation score mistaken for correctness |
| Coverage-guided fuzzing | Small deterministic parser/transformer API | Valid inputs, bounded runtime, appropriate instrumentation | Invalid inputs dominate; stateful setup explodes |
| Static/type analysis | Build/type invariant available | Native project configuration | Warnings mistaken for issue correctness |
| Repository-grounded rubric | Execution limited or semantic boundary unclear | Path/contract evidence and explicit uncertainty | Confident hallucinated requirements |
| Dependency/caller inspection | Public API or shared utility edit | Bounded relevant graph | Huge context and unhelpful graph complexity |
| Behavioral clustering | Approved candidate pool | Valid discriminating inputs and independent tests | Wrong majority wins |
| Router/hidden-state signal | Competitive self-hosted model already available | Internal access, disjoint calibration, cheap baseline | Expensive instrumentation with tiny gain |

A promising combination is **one issue-specific probe + targeted existing regressions + a small contract review + a budget-aware stopping rule**. An ambitious approved-search combination adds **a small diverse candidate set + reliability-aware evidence aggregation + active discrimination**. A resource-heavy research combination adds **tree search or routing-based steering**, but only after establishing that simpler approaches leave a measurable bottleneck.

## 8. Publication prospects and decisive experiments

The following are research hypotheses, not novelty claims. A further forward/backward citation review is required before choosing the paper's contribution. Related work already contains reproduction generation, adaptive input selection, rubric verification, and many-agent repair; the contribution needs a sharper empirical or algorithmic distinction.

### RQ1 — When does verification improve repair rather than consume budget?

**Hypothesis:** The information and reliability of feedback predict gains better than the number of tests written.

Compare: ordinary solver; mandatory-test prompt; observation-only diagnostics; contract-grounded reproduction; reproduction plus semantic failure review; and an adaptive policy that chooses among these. Hold model, scaffold, repository access, and total budget fixed. A second comparison can freeze the trajectory prefix/current patch, randomize the feedback artifact, then allow an equal-budget continuation. Holding all future actions fixed would measure feedback or judge quality, not its effect on repair behavior.

Measure resolved tasks, cost, time to useful diagnosis, oracle-validity rate, number of semantic assertion revisions, invalid-test rate, and regressions introduced after an initially plausible repair. Do not use “not significant” as evidence of equivalence; preregister an equivalence margin if that is the claim.

**Failure condition:** The adaptive approach only matches a cheaper prompt or gains disappear under matched wall-clock cost. A well-designed negative result can still explain when testing does and does not help.

### RQ2 — Can a verifier transfer across languages without per-language prompt tuning?

**Hypothesis:** A shared evidence schema with native execution adapters transfers better than language-specific procedural prompts.

Train/tune the controller on a subset of languages and hold out one language entirely. Compare a single generic prompt, per-language prompts, and the shared contract/evidence controller. Separate adapter failures from reasoning failures. Include small and large suites, dynamic and static typing, and deterministic versus environment-sensitive tasks.

Measure cross-language resolution, setup success, invalid-probe rate, token cost, and change in confidence calibration. The later challenge languages make this immediately useful, but public challenge performance alone is not enough evidence. Use external tasks disjoint by repository and time.

**Failure condition:** Gains require hand-tuning each new language or are explained entirely by fixing installation bugs.

### RQ3 — Does independent oracle construction reduce self-confirming repairs?

**Hypothesis:** Separating contract extraction and expected-output justification from the proposed patch reduces false acceptance.

Use the same current patch and context budget; compare a verifier that sees the repair explanation to one that first constructs its criteria from issue/original code. Include deliberately plausible incorrect patches on external datasets. Audit whether the model changes the test expectation to agree with a repair without new specification evidence.

Measure false acceptance, false rejection, calibration, and downstream final resolution. Compare expert-model versus same-model verification so model capability does not masquerade as independence.

**Failure condition:** Blinding removes useful context and rejects correct alternatives, or independent review costs more than simply improving the solver.

### RQ4 — Can active diagnostic selection beat exhaustive checking?

**Hypothesis:** A small number of probes selected to reduce current uncertainty gives better success per wall-clock second than a fixed validation checklist.

For the conservative path, diagnostic actions discriminate root-cause hypotheses within one current patch. For organizer-approved candidate search, use surviving-candidate disagreements. Compare random probe ordering, cheapest-first, fixed regression sequence, and adaptive selection. Log the controller's uncertainty before/after each result.

Measure final resolution, cumulative verification CPU time, informative-probe yield, and cases where confident early stopping was wrong. Any learned action-value model must be evaluated on unseen repositories.

**Failure condition:** Selection overhead exceeds the execution saved, or the policy learns benchmark-specific test naming patterns.

### RQ5 — How much ensemble diversity survives selection?

**Conditional on organizer approval for challenge use; external research can proceed under its own rules.**

Compare homogeneous sampling, model-family diversity, localization diversity, and hypothesis diversity at fixed total inference and execution budgets. Freeze candidate pools and compare vote, rubric, test-based, and active selectors. Report coverage, selected resolution, selection loss, and the number of correct minority candidates rejected.

A candidate-count curve alone is insufficient. The key result would show which kind of diversity creates useful correct solutions and whether a deployable selector can recover them.

**Failure condition:** Diversity improves oracle coverage but not selected resolution, or gains require a stronger paid judge that dominates the budget.

### RQ6 — Can the evidence trail predict and prevent final-artifact failure?

**Hypothesis:** Hashing tested states and requiring a final evidence-to-diff consistency check reduces failures that ordinary agent metrics miss.

On external tasks, compare the live working tree, exported diff, and clean replay. Classify missing files, environment-only repairs, outdated tests, timeout-finalization failures, and dependence on caches. Keep the supplied challenge harness unchanged.

This may be a strong systems component but is unlikely to be sufficient methodological novelty on its own. Its main practical value is preserving otherwise correct work.

## 9. Experimental design that supports a credible paper

**Proposal:** Use external development and held-out test sets; do not tune on private challenge outcomes. Maintain separate labels for public-stage exploration, fixed-policy confirmation, and final competition runs. Document every policy change and when it was frozen.

A compact but meaningful progression is:

1. Establish a capable plain solver and verify artifact/export reliability on permitted external tasks.
2. Add only the evidence ledger and error classification; assess overhead and diagnostic value.
3. Add targeted reproduction or rubric review independently, then together.
4. Compare fixed versus adaptive validation budgets.
5. If permitted, add a small candidate pool and evaluate selectors on identical archived candidates.
6. Evaluate unknown-language transfer and independent repository holdouts.

Predeclare the primary endpoint as task resolution under a specified budget. Report exact denominators, invalid-environment exclusions, model versions, scaffold commit, prompt/config hashes, seed policy, timeouts, and artifact replay policy. If repeated runs are allowed on external data, report paired outcomes and uncertainty rather than only the best seed. Use task-paired comparisons; account for repository clustering and multiple ablation comparisons.

The current 49-task public set has a granularity of approximately **2.04 percentage points per task**. One or two extra fixes are operationally valuable but weak standalone evidence for a general algorithmic claim. Report counts, language breakdowns, confidence intervals, and qualitative failure cases; avoid drawing broad scientific conclusions from that set alone.

Do not silently remove difficult environment cases after seeing model outcomes. Define environment exclusions before comparison, keep an all-tasks view, and report an environment-valid subset separately. If using external reference patches to assess generated-test quality, keep that evaluation process isolated from generator/selector inputs and preserve provenance.

A plausible artifact package contains controller code, adapters, prompts, external split manifests, execution-event schema, test/patch version history, negative-result cases, budget curves, and replay scripts. Release only materials permitted by dataset and challenge terms.

## 10. Concrete priority order

| Priority | Work item | Competition value hypothesis | Research value | Prerequisite |
|---|---|---|---|---|
| P0 | Baseline environment and final diff reliability | Avoid preventable zeroes | Reproducibility foundation | Valid runner and allowed external tasks |
| P0 | One-trajectory evidence ledger and semantic error categories | Reduce wrong-direction debugging | Process analysis | Lightweight instrumentation |
| P1 | Targeted regression + valid reproduction + contract review | Better confidence without huge search cost | Test-quality versus quantity study | Reliable baseline checks |
| P1 | Adaptive stopping and time reserve | Preserve resources for useful actions | Budget-controlled evaluation | Per-action cost logs |
| P1 | Language adapter interface and held-out-language experiment | Prepare for added languages | Transfer contribution | External multilingual tasks |
| P2 | Small diverse candidate pool and grounded selection | Recover complementary solutions | Selection/diversity study | Explicit organizer approval |
| P2 | Active discriminating probes | Improve ambiguous decisions efficiently | Stronger algorithmic prospect | Reliable oracles and cost model |
| P3 | Full MCTS / debate committee | Possible recovery from planning traps | Search ablations | Evidence simpler methods plateau; rule approval |
| P3 | Router-guided steering / learned verifier training | Uncertain short-term return | Specialized longer-term paper | Competitive self-hosted model, compute, rule approval |

The immediate design decision is therefore to make the single trajectory **more observable and better grounded**, then add expensive branching only when both evidence and rules support it. The intended winning system should be selected by controlled results on a relevant external distribution, not by combining the largest number of fashionable components.

## 11. Limits of this research pass

The archive contains papers and extracted text, not reproduced experiments. Monetary figures in the reading log are historical, paper-specific reports. No current API budget, model endpoint performance, or availability is inferred from them. Full-paper method details were checked selectively; source records specify reading depth. Several papers are preprints, and apparent novelty remains to be checked through a broader systematic citation search.

No challenge task solution, gold patch, evaluation-test configuration, test patch, or task-specific upstream fixing commit was inspected for this chapter. The root and upstream READMEs were the only local challenge documents consulted. All proposed agent implementation and experiments remain future work.
