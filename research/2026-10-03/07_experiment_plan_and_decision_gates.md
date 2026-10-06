# Experiment plan and decision gates

This is an executable research plan, not a report of completed model experiments. No solve rates, confidence intervals or spending figures in this chapter represent runs performed by us. Calendar dates follow the current competition page; confirm boundary times before submitting.

## 1. Workstreams and dependencies

| Workstream | Deliverable | Depends on | Success gate |
|---|---|---|---|
| Harness reliability | Reproducible task lifecycle, logs, patch collection, packaging | Docker/Harbor/provider integration | Representative tasks start, complete and retain valid artifacts; infrastructure failures diagnosed |
| Baselines | Strong simple model/scaffold comparison | Harness | Same tasks, same budgets, preserved traces |
| Generalization | External multilingual development and final holdout | Task licensing, overlap audit, working verifiers | Split frozen before tuning; all exclusions logged |
| Method | One mechanism-driven improvement | Baseline failure analysis | Paired gain or useful cost reduction without hidden leakage |
| Competition | Frozen system and genuine Harbor submission | Rules resolved, tested artifact | One run, correct task set, no hand-selected patches |
| Paper | Reproducible evaluation and supported claims | Method + independent evaluation | Distinguishable from prior work, adequate controls and limitations |

Parallelize workstreams, but do not let parallel development silently share evaluation labels with solver development. Team members should have named ownership of configuration, run execution, data split, and analysis.

## 2. Phase 0: establish trust in the measurements

Suggested window: October 3–5. The first model experiment retains the workspace's Luna preference if a valid endpoint/integration is available. Do not infer that a desktop model identifier is usable through Harbor.

1. Record host architecture, Docker allocation, free disk, exact Harbor version, task digests, container digests and provider route. Do not record credential values.
2. Run organizer-supported oracle smoke checks in a separate infrastructure workflow. Store their outputs away from solver-readable data. A failed oracle indicates a measurement-validity problem: environment/harness failure, invalid task, or reference/test mismatch are possible. It is not evidence of model weakness, and does not uniquely diagnose infrastructure.
3. Verify one representative task per available language can be launched and leaves a collected diff and trajectory. Select for infrastructure coverage, not known solution simplicity. If using public task labels for selection, document that they were development data.
4. Validate patch collection on benign external fixtures covering modified/new/deleted files, empty patches, timeouts and binary changes. Do not modify the official collector to make results look better.
5. Confirm a task can execute tests already in its repository using its documented build system. Separate original tests from injected evaluation tests.
6. Validate provider response parsing and a bounded retry policy on synthetic requests. Record whether a retry repeats a transport request or launches a new solve; the latter is an attempt-policy issue.

**Exit gate:** we can attribute failures to model behavior versus infrastructure and retain evidence for every outcome. If this gate fails, stop increasing model complexity.

## 3. Phase 1: model × scaffold baseline

Suggested window: October 5–8. Use an external pilot set for broad design choices, then public MERA for permitted development. An example pilot is 30–60 diverse external tasks; that is a resource planning range, not a statistically sufficient final evaluation.

| ID | Configuration | Question |
|---|---|---|
| B0 | Initial Luna integration, minimal terminal scaffold | Does our intended first model work end-to-end? |
| B1 | Strong available model, same scaffold | How much is capability rather than scaffolding? |
| B2 | Another available model family, same scaffold | Is there meaningful complementarity? |
| B3 | B1 model with a richer agent scaffold | Does scaffold help under matched total budget? |
| B4 | B1 with deliberately simpler prompt/state | Does extra process actually help? |

Do not select providers solely from historical paper leaderboards. Record the exact endpoint and model snapshot supplied during the run, reasoning setting, sampling setting, token accounting, system prompt hash and tool versions. A model alias may drift. Model availability, prices and permissions require verification when execution begins.

Use the same frozen task IDs and wall-clock cap across paired configurations. Also compare at matched monetary or token budgets when the scientific claim is efficiency. These are different controls; both may be necessary. Equal output-token caps do not imply equal total cost. Control or record image/build/prompt-cache warmth, concurrency, host contention and run order. Randomize or block execution order and report cold-start setup separately, especially for CPU-heavy suites.

**Exit gate:** nominate a baseline based on resolved tasks, operational reliability, cost and language breakdown, with uncertainty visible. Keep the runner/model comparison separate from claims about our proposed method.

## 4. Phase 2: identify the limiting mechanism

Suggested window: October 7–10, overlapping baseline analysis. Inspect failed trajectories without reading gold fixes into the solving system. For external research datasets, post-run gold comparison may be performed by an isolated evaluator if the dataset permits it; label that analysis and never feed it into a claimed held-out rerun.

Classify outcomes using the earliest defensible failure cause, plus secondary causes:

| Code | Failure | Observable evidence | Candidate intervention |
|---|---|---|---|
| INFRA | Container, setup, disk, toolchain, endpoint | Lifecycle logs before meaningful solve | Environment preflight/cache |
| LOC | Relevant code never found | Search/inspection trace, isolated evaluator audit | Better lexical/symbol/graph retrieval |
| SPEC | Wrong or incomplete intended behavior | Issue-to-claim mismatch | Grounded specification record |
| API | Imagined symbol or version-incompatible use | Parse/type/runtime diagnostics | Context retrieval, version-aware checks |
| EDIT | Bad patch mechanics | Apply/syntax errors | Structured edits + immediate diagnostics |
| REG | Fix introduces another failure | Stable available tests or final verifier | Scope/impact checks |
| ORACLE | Generated expected result is unsupported | Test provenance and requirement audit | Independent oracle derivation |
| LOOP | Repetition with no new evidence | Same command/state/action sequence | Loop detection + new hypothesis |
| TIME | Deadline before useful completion | Phase timings and outstanding tools | Adaptive time allocation |
| STATE | Earlier evidence becomes stale or lost | Hash/version mismatch | Evidence retention/invalidation |
| SELECT | Correct candidate existed, selected wrong one | Offline research evaluator only | Better ranker; conditional search |
| ARTIFACT | Correct work not collected/submittable | Diff/job structure | Collection and packaging preflight |
| UNKNOWN | Evidence cannot distinguish causes | Ambiguous trace | Preserve uncertainty, improve instrumentation |

Use at least two independent annotators for a publication subset, adjudicate disagreements, and report both agreement and ambiguous cases. Do not force every failure into a preferred category.

**Exit gate:** choose at most two initial method interventions linked to frequent, reproducible errors. The observed bottleneck should justify the experiment.

## 5. Phase 3: controlled component experiments

Suggested window: October 9–20, with private-stage work only under its rules. The following matrix is a candidate experiment sequence, not a commitment to run every cell.

| ID | Baseline + intervention | Main comparison | Necessary secondary measurements |
|---|---|---|---|
| E1 | Structured evidence record | Generic summary with same length budget | Stale claims, repeated inspections, unsupported facts |
| E2 | Evidence invalidation after edits | E1 without invalidation | Version mismatch, repair reversals |
| E3 | Capability-discovered language adapter | Fixed generic terminal policy | Unsupported-language failures, setup time |
| E4 | Targeted validation by uncertainty | Same budget with fixed test quota | Oracle accuracy, information gained, regressions |
| E5 | Bounded graph retrieval | Lexical+symbol retrieval | Localization and index overhead |
| E6 | Read-only independent reviewer | Same total budget spent on solver | Found issues, false alarms, model dependence |
| E7 | Predeclared model routing | Best single model and random mixture | Router regret, language transfer, cost |
| E8 | Conditional candidate selection | Fixed candidate set with simple rankers | Coverage, selection accuracy/regret |

Use a staged design: E1 alone, E4 alone, E1+E4. If the combined gain is smaller than individual gains, investigate overlap or harmful interaction rather than report only the best cell. A factorial design for two components is affordable and more interpretable than searching dozens of prompts.

**Promotion gate:** an intervention must show a plausible mechanism and useful paired improvement on development tasks, or a defensible cost reduction at similar success. A single extra public MERA solve is a competition signal, not sufficient proof of a general method.

## 6. Phase 4: transfer and robustness

Suggested window: October 20–November 8. Freeze the principal research method before final holdout evaluation.

- **Repository holdout:** no repository from final evaluation contributes training trajectories, prompt tuning or ranker labels. If strict repository disjointness is impossible, report the overlap and add a disjoint subset.
- **Temporal holdout:** tasks collected after the training/data snapshot where possible. A release timestamp alone does not prove a foundation model never saw related material.
- **Language holdout:** tune on some languages, evaluate on an excluded language. Rotate holdouts on external data. Do not guess the undisclosed competition languages.
- **Tool degradation:** missing parser, unavailable graph, absent test runner, blocked network, long compilation, flaky test. The fallback should remain useful.
- **Model transfer:** evaluate the same method on at least two model families/capability levels if resources permit. An improvement that only works with one model is still publishable if scoped honestly.
- **Budget curves:** evaluate low/medium/high caps with actual cost and duration. Extra compute can mask inefficient reasoning.
- **Semantic audit:** independently inspect a prespecified sample of accepted and rejected patches, including apparent regressions, with an adjudication procedure.

**Exit gate:** the method's scope is known. A method that helps Python only is not described as language-neutral effectiveness merely because its code is written around a terminal.

## 7. Phase 5: freeze and final competition execution

Suggested window: November 9–15 for stabilization; November 16–18 for Stage III under organizer rules.

Freeze configuration, prompt/tool hashes, model snapshots or recorded aliases, adapter registry, network requirements, data manifests and resource budgets. Retain a previously validated simpler configuration as an operational fallback; select it using predefined infrastructure criteria, not hidden task outcomes.

Before submission, check task set equality, exactly one trial per task, job metadata integrity, per-trial rewards as recorded by the harness, all collected patches, trajectory presence, ZIP root layout, and absence of manually edited results. Preserve the original directory and hash the archive. Do not merge successes from different jobs.

Private submission quota is an upper bound, not a target. Use a submission to answer a predeclared generalization question or validate a frozen release. Excessive adaptation to a hidden leaderboard can become another form of overfitting even without raw test access.

## 8. Statistics and decision interpretation

For paired binary outcomes, retain the full contingency table: both succeed, baseline only, method only, both fail. Estimate the paired improvement and an interval; use exact McNemar/binomial reasoning on discordant tasks when appropriate. With multiple tasks per repository, report repository-aware uncertainty, for example a cluster bootstrap. Resampling assumptions must match the intended generalization population.

Do not use 49 tasks × several seeds as if they were hundreds of independent tasks. Repeated runs estimate stochastic variation on the same problems; they do not create new repositories or languages. Research seeds belong on allowed external tasks or explicitly permitted public development runs, never as extra hidden competition attempts.

Choose a primary endpoint before the final holdout: resolved-task rate under a fixed budget is a natural one. Treat token cost, time, language effects and patch quality as secondary endpoints or prespecified co-primary criteria. Report all tested variants and stop rules; distinguish confirmatory from exploratory findings. Address multiple comparisons if many hypotheses are tested.

A rough planning calculation: for an unpaired Bernoulli rate near 0.5, the standard error is about `0.5/sqrt(n)`, so n=49 gives about 7.1 percentage points and n=400 about 2.5 points. These are illustrative independent-sampling approximations, not final paired-study power calculations. Power depends on the expected discordant fraction, repository clustering and effect size. Estimate those from a pilot, then perform a design-specific simulation.

## 9. Resource scenarios without invented prices

| Scenario | Recommended work | Defer |
|---|---|---|
| Constrained | Minimal reliable solver; 2–3 model/scaffold pilots; one grounded-method hypothesis; selective full-text reading already archived | Large candidate populations and RL |
| Moderate | Paired external multilingual evaluation; two core component ablations; limited model transfer; independent patch audit | Training a large base model |
| Expanded | Larger external holdout; compute-matched routing/search if permitted; small verifier/SFT training; repeated research seeds | Uncontrolled sweep of every combination |

Run cost is measured as `sum(uncached_input_tokens × input_rate + cached_input_tokens × cached_rate + output_tokens × output_rate)/1e6`, plus machine hours and storage. Some providers include cached tokens in their reported total input count; subtract them before computing uncached input, and account for reasoning tokens exactly once under the provider's charging semantics. Snapshot prices at execution time. Reserve budget for failed jobs, validation and replication. None of these scenarios authorizes paid infrastructure or a particular spending amount.

## 10. Stop, promote and rollback rules

- Stop a component experiment when its premise is disproven, its implementation invalidates the comparison, or a predeclared futility/budget condition is met. Keep the negative result.
- Promote only after verifying both the performance difference and the mechanism-related traces. Do not treat test green checks as proof that the method itself generalizes.
- Roll back an integration that increases infrastructure failures or violates provenance, even if a small development sample scores higher.
- Freeze the paper claim when entering confirmatory evaluation; if new results change it, label the new analysis exploratory and obtain a fresh holdout for a new confirmatory claim.
- Completion of this research dossier does not mean the experimental plan has been executed. Run records remain empty until actual execution.
