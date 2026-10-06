# Research prospects and publication theses

These are **proposed hypotheses**, not claims of novelty established beyond the reviewed literature and not empirical results. The immediate competition strategy is in [06](06_combinations_and_recommended_system.md). The evaluation and venue constraints are in [05](05_evaluation_and_publication.md) and [01](01_challenge_rules_and_competitive_target.md). A paper should explain a transferable mechanism, not merely report a higher public leaderboard number.

## 1. Most promising thesis: evidence-aware repair under a fixed budget

**Question:** can an agent solve more repository issues by explicitly tracking uncertain requirements, evidence provenance and evidence invalidation, while spending its next unit of runtime on the most informative action?

**Proposed method:** a small evidence table connects issue requirements to observed code, execution results, unresolved hypotheses and the artifact version on which each observation was made. After an edit, dependency-aware invalidation marks affected evidence stale. The action policy chooses among inspection, reproduction, regression checks, editing and finishing. Start with interpretable rules and compare to a learned policy only if enough external data exists.

**Nearest prior art and novelty risk:** [TrajSpec](https://arxiv.org/abs/2607.07882) already structures trajectory-derived specification evidence; [Assurance Envelopes](https://arxiv.org/abs/2609.16302) formalizes minimum-support selection with supplied obligations. Test-directed repair, active testing and stateful agents are established. A new name for a scratchpad is not enough. The narrower potential contribution is **online, version-aware evidence management coupled to action selection within one trajectory, evaluated under language and repository shift**.

**Minimum decisive experiment:** compare transcript-only, generic summary, structured evidence without invalidation, evidence with invalidation, and full adaptive action policy. Match model, data, wall time and approximate total cost. Annotate stale/unsupported claims on a blinded trace subset. Randomized controlled ablations supply evidence about causal effects; the timing of error reductions in traces is diagnostic support, not causal identification by itself.

**Falsification:** no advantage over a length-matched summary; no improvement after matching compute; gains disappear outside Python; or manually corrected evidence helps but automatic evidence extraction does not. Each outcome is informative and should narrow the claim.

**Competition relevance:** high if lightweight. **Implementation effort:** medium. **Publication potential:** medium-to-high only with a clear mechanism and rigorous held-out evaluation. These are planning judgments.

## 2. Validate when useful: learning the value of a check

**Question:** when does testing add enough information to justify its time cost, and when is another code inspection or edit preferable?

**Method:** estimate the value of an available check from the current uncertainty, likely outcomes, runtime and whether it can change the next decision. Initially use explicit categories: reproduction unavailable, reproduction relevant, competing fault hypotheses, likely regression, setup failure. Distinguish executing an existing trusted test from inventing a new behavioral oracle.

**Prior-art boundary:** the [verification chapter](03_verification_search_and_ensembles.md) covers test generation, differential testing and negative findings about more tests. Novelty would come from a causal, budget-matched study of **when** checks are useful and a transferable selection policy, not another universal “write tests first” prompt.

**Design:** randomized policy assignment on external tasks; fixed-quota versus reproduce-first versus uncertainty-directed checks. Record decisions changed by evidence, wrong-oracle rate, regression detection, resolution, time and money. Ablate model confidence as the utility signal; confidence alone may be poorly calibrated.

**Falsification:** a simple fixed schedule performs equally well, the utility model cannot rank checks better than chance, or tests help only because they receive more compute. **Effort:** medium. **Competition value:** high if long test suites are costly. **Paper value:** high for a well-designed empirical study, including a nuanced negative result.

## 3. Transfer through capability discovery rather than language assumptions

**Question:** can a repair controller adapt to unfamiliar languages by discovering repository tooling and representing capabilities explicitly?

**Method:** discover manifests, test commands, compiler/parser versions and available tooling; expose standard operations with capability and confidence fields. A parser can report “unsupported” rather than return an empty graph interpreted as complete. Retain lexical and terminal fallbacks. Learn general policies from multiple languages without hard-coding hidden competition languages.

**Novelty risk:** language adapters and generic terminal agents already exist. The research claim needs systematic **failure-aware capability negotiation and transfer measurement**, not simply support for another language.

**Design:** leave-one-language-out external tasks, unfamiliar framework holdouts, induced tool failures and version mismatches. Compare universal prompt, all language skills, oracle-selected adapter (diagnostic upper bound), discovered adapter, and discovered adapter without fallback. Include setup time in budget.

**Falsification:** the model already discovers tools equally well, adapter overhead erases the benefit, or oracle adapters help but automatic detection fails. **Effort:** medium. **Competition value:** high because private stages introduce unknown languages. **Paper value:** medium unless combined with a new characterization of cross-language failures.

## 4. Patch selection under correlated and unreliable test oracles

**Question:** how should a system combine generated tests when many tests share the same mistaken assumption?

**Method:** attach provenance to each expectation, cluster tests by underlying behavioral claim, and score evidence groups rather than raw pass counts. Separate expected behavior derived from the issue from behavior copied from a candidate patch. Measure candidate disagreement and deliberately seek checks that discriminate competing fixes.

**Prior-art boundary:** CodeMonkeys, S*, Agentless and differential methods already combine generation and selection. [R2E-Gym](https://arxiv.org/abs/2504.07164) combines execution and learned verifiers, while SWE-Gym and Agentic Rubrics also study learned/contextual selection. The opportunity is a **dependence-aware selector with explicit oracle reliability**, especially across languages and incomplete specifications; generic hybrid verification is already established.

**Design:** fixed candidate pools on external tasks, selectors trained without evaluation labels, perturbed oracle tests, wrong-expectation annotations, and matched compute. Report candidate coverage, selection accuracy, regret and final resolution separately.

**Falsification:** clustering adds no value beyond deduplication; trained reliability does not transfer; or the gain depends on hidden verifier feedback. **Effort:** medium-to-high. **Competition value:** conditional on internal-search permission. **Paper value:** potentially high, but a crowded area requiring careful nearest-neighbor comparison.

## 5. Harness–model interaction across languages

**Question:** is there a universal best scaffold, or do models and languages require different interfaces and state policies?

**Method:** a controlled matrix of models, minimal/rich scaffolds, context policies, language families and budgets. Use identical tasks and frozen versions. Observe which failure categories each scaffold changes.

**Novelty risk:** recent work already studies harness/model effects (see [architecture](02_agent_architectures_and_localization.md) and [evaluation](05_evaluation_and_publication.md) chapters). A useful extension must add multilingual transfer, contemporary model controls, principled cost accounting or reproducibility insights; repeating the general conclusion is weak.

**Design:** factorial or fractional-factorial evaluation chosen before seeing results, interaction estimates with repository-aware uncertainty, and paired public artifacts. Avoid ranking models on different scaffolds while attributing all differences to the model.

**Falsification:** interactions are smaller than run variance, or the proposed matrix cannot isolate the components. **Effort:** mostly evaluation cost. **Competition value:** high for selecting the system. **Paper value:** medium-to-high if the dataset and controls are strong.

## 6. Budget-aware recovery from early wrong diagnoses

**Question:** can an agent detect that its current explanation has stalled and recover without wasting most of its attempt?

**Method:** track repeated actions, unchanged failures, unsupported assumptions and contradictions. Trigger a diagnostic reset of the explanation while preserving verified facts and current code state. This differs from launching an independent best-of-N solve; organizer confirmation is still prudent if reset semantics approach a restart.

**Design:** compare fixed reflection intervals, repetition detector, contradiction-driven reset and no reset at matched total budget. Use natural and controlled misleading early cues. Measure recovery rate and harm to already-correct solutions.

**Novelty risk:** reflection, backtracking, MCTS and finite-state repair are established; the contribution would need a specific reliable trigger and evidence of transfer. **Effort:** low-to-medium. **Competition value:** medium. **Paper value:** medium if recovery is measured causally.

## 7. From failure traces to language-balanced curricula

**Question:** can synthetic tasks targeted at actual agent weaknesses improve underrepresented languages without sacrificing general repair performance?

**Method:** classify external development failures, synthesize realistic bugs in disjoint repositories, validate task solvability, and train a small specialist or full agent. Balance by failure mechanism, not only language counts. Retain natural and synthetic evaluation separately.

**Prior-art boundary:** SWE-smith, R2E-Gym, Self-play SWE-RL and [Socratic-SWE](https://arxiv.org/abs/2606.07412) substantially overlap this direction. Novelty must be language transfer, realistic data quality, a new feedback signal, or measurable efficiency—not generic synthetic bug generation.

**Design:** random mutations, language-balanced random tasks, weakness-targeted curriculum and matched-token training. Include [SERA](https://arxiv.org/abs/2601.20789) as an SFT/soft-verification alternative to expensive fully verified RL. Use held-out repositories and languages; audit duplicate patches and accidental task overlap. Report training compute and all filtering costs.

**Falsification:** gains remain on synthetic bugs but disappear on natural issues; curriculum merely repeats benchmark styles; or stronger SFT beats complicated RL. **Effort:** high. **Competition value:** uncertain in the short runway. **Paper value:** potentially high with adequate resources.

## 8. Semantic correctness beyond benchmark acceptance

**Question:** which classes of accepted patches remain wrong, and can low-cost independent checks identify them?

**Method:** independently audit a prespecified sample using requirement-grounded tests, property checks, differential behavior on unaffected inputs and human review. Distinguish true alternatives from exact-reference-matching bias. The [APR hallucination study](https://arxiv.org/abs/2609.04909) and benchmark audits in [05](05_evaluation_and_publication.md) motivate this problem, but their results do not establish error rates for MERA.

**Design:** separate official accepted/rejected labels from adjudicated correctness, blind reviewers to model identity, use disagreement resolution and report ambiguous requirements. Do not tune the solver on this final audit and then reuse it as a held-out evaluation.

**Falsification:** added checks are themselves unreliable, mostly reject legitimate alternatives, or require a gold solution unavailable in the real setting. **Effort:** medium with human expertise. **Competition value:** indirect. **Paper value:** high if the study contributes a reliable taxonomy and usable artifact rather than an anecdotal critique.

## 9. Reproducibility under emulation, networking and toolchain shift

**Question:** how much measured repair performance changes because of execution infrastructure rather than reasoning?

**Method:** replay identical saved patches and deterministic non-model stages across native amd64 and emulated arm64 hosts, dependency/cache conditions and controlled resource limits. Then, separately, study end-to-end agent behavior under those conditions. Replay of patches isolates verifier effects; fresh model runs confound model stochasticity and therefore require paired repeated research trials.

**Design:** runtime distributions, timeout rates, test outcome stability, environment fingerprints and repair-score changes. Include unsuccessful and non-reproducible cases. Never silently drop infrastructure failures from the competition denominator.

**Novelty risk:** benchmarking reproducibility is established; useful novelty needs a substantial multi-language dataset, reproducible failure evidence and proposed corrective reporting. **Effort:** medium. **Competition value:** high operationally. **Paper value:** medium, potentially an empirical/artifact paper.

## 10. Negative-result paper on unnecessary agent complexity

**Question:** which commonly recommended components fail to help after controlling model, compute and data exposure?

**Method:** prespecified ablations of role-based multi-agent dialogue, broad skills, reflection, graph retrieval, mandatory tests and candidate count. Analyze where components help, hurt or consume resources without changing outcomes.

**Design:** equivalence/non-inferiority methods require justified margins and power; a nonsignificant superiority test does not prove equivalence. Report effects and intervals, not just p-values. Predeclare a small set of hypotheses rather than search for an interesting null after many experiments.

**Novelty risk:** “simple is better” is already a common result. The publishable contribution must identify the conditions and mechanisms, especially language/model/budget interactions. **Effort:** evaluation-heavy. **Competition value:** high by avoiding wasted complexity. **Paper value:** credible if rigorous, regardless of whether our proposed complicated method wins.

## 11. Recommended paper portfolio

Focus the main method paper on **one** thesis: evidence-aware repair with adaptive validation, or capability-aware multilingual transfer. Use the other as an ablation or a separate future project only if it has independent evidence. Keep the competition report factual: official protocol, architecture, reproducibility and result.

Potential working title, not a promised publication: *When to Inspect, Test, or Edit: Evidence-Aware Repository Repair under Fixed Budgets*. A viable story is: (1) characterize an observed failure, (2) propose a minimal mechanism addressing it, (3) demonstrate matched-budget improvements on fresh multilingual tasks, (4) explain failures and transfer limits, and (5) release runnable artifacts and de-identified/credential-free traces where licenses permit.

Before claiming novelty, update the nearest-prior-art search at submission time, read the exact competing method sections, and record a comparison table of differences in information access, action policy, evidence state, training, compute and evaluation. A competition win supports practical relevance; it does not substitute for those comparisons.
