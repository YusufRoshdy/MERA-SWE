# Strategy brief: win the challenge and produce defensible research

**Recommendation:** build a reliable, portable single-trajectory repair agent first. Add grounded evidence tracking and selective validation, then retain only extensions that improve matched-budget results on disjoint tasks. Keep large candidate search and ensembles as explicit rule-dependent research branches. Treat full-agent training as a separate investment after a strong inference baseline exists.

This recommendation is a synthesis of the reviewed sources and challenge constraints, not a measured MERA result. No strategy can guarantee first place. The purpose of this dossier is to choose and test the strongest plausible strategy efficiently, while preserving a credible publication path.

## The facts that most change our decisions

1. **Private-stage transfer matters.** The [competition page](https://ods.ai/competitions/swe-mera-challenge) introduces an undisclosed language in Stage II and another in Stage III. A Python-heavy scaffold or a workflow tuned only to the 49 public tasks is a weak strategic bet.
2. **The public score is coarse.** One task changes the score by 2.04 points. The current [leaderboard](https://ods.ai/competitions/swe-mera-challenge/leaderboard) lead of 81.63% is consistent with 40/49. Beating this snapshot requires at least one additional task on the same denominator, but says little about future private ranking.
3. **One final patch does not imply one sample.** Many papers report a selected final answer after substantial internal search. Candidate count, testing budget, information access and selection method must accompany a score. See [protocol evidence](03_verification_search_and_ensembles.md).
4. **More process can be neutral or harmful.** Recent studies motivate testing the usefulness of generated tests, skills, graphs and complex harnesses rather than assuming they help. Their effects depend on models, tasks and budgets. See [architecture](02_agent_architectures_and_localization.md), [verification](03_verification_search_and_ensembles.md), and [reading logs](reading_logs/README.md).
5. **Evaluation quality is part of the research problem.** Fresh tasks reduce some contamination risks; they do not automatically eliminate invalid specifications, weak tests or infrastructure errors. Preserve official results and separately audit semantic validity where permitted. See [evaluation design](05_evaluation_and_publication.md).
6. **The ICSE 2027 main-paper deadline has passed.** The [official CFP](https://conf.researchr.org/track/icse-2027/icse-2027-research-track) lists June 30, 2026. A challenge report, relevant later workshop/conference, journal or preprint needs its own verified route.

## First system to build

Start with a minimal terminal-based agent and the user's previously agreed Luna integration experiment, once actual Harbor/provider compatibility is established. That is an integration starting point, not a claim that Luna is the best competition model. Compare stronger available models under the same scaffold and budgets before committing.

The solver should discover repository tooling, navigate from symptoms and symbols, distinguish observed facts from assumptions, revise one evolving patch, and run focused checks while reserving time for finalization. Keep an evidence record tied to actual source and tool versions. A correct-looking patch is not enough if it times out, breaks existing behavior, misses the collected diff, or cannot be traced to the submitted run.

Add language-specific analysis only behind a fallback to basic source inspection and shell commands. An unsupported graph parser should cost little and degrade gracefully. Prefer a read-only critique stage before deploying multiple independent solvers; the reviewer can use the same model and remain inside the ongoing trial.

## Ranked investment decisions

| Rank | Investment | Why it comes here | Evidence needed to continue |
|---:|---|---|---|
| 1 | Harness/provider/patch reliability | Every failed lifecycle can lose an entire task | Valid runs and retained artifacts on representative environments |
| 2 | Strong model × simple scaffold comparison | Avoid attributing model gains to orchestration | Paired task outcomes, cost and language breakdown |
| 3 | Grounded requirement/evidence state | Plausible response to specification and context errors | Improvement over a length-matched ordinary summary |
| 4 | Selective reproduction/regression checks | Aims at useful evidence under limited time | Better results than fixed test quotas at matched budget |
| 5 | Symbol/graph retrieval and capability adapters | Address measured localization/tool gaps | Transfer beyond known repositories/languages |
| 6 | Reviewer or static model routing | Can exploit complementary capabilities cheaply | Gain beyond spending equal compute on one solver |
| 7 | Small candidate portfolio and selector | Useful if candidate coverage exceeds selected success | Organizer interpretation and offline selection evidence |
| 8 | SFT/localizer/verifier training | Narrow learned components can be cheaper than full RL | High-quality external data and clear failure target |
| 9 | Full RL, large MCTS, many-agent search | Potentially powerful but costly and harder to attribute | Strong baseline, data/compute resources and justified bottleneck |

Full component coverage, including classical repair, synthesis, fuzzing, metamorphic testing and training variants, is in the [approach catalog](09_approach_catalog.md). Concrete combinations and anti-patterns are in [06](06_combinations_and_recommended_system.md).

## Best paper direction

The leading thesis is **evidence-aware repair under fixed budgets**: decide whether to inspect, test, edit or finish based on unresolved requirements, grounded observations and the current source state. The potential contribution is not a generic scratchpad or another reviewer role; it is the measured effect of version-aware evidence and action selection under repository/language shift.

The closest alternatives are capability-aware multilingual transfer, dependence-aware patch selection with unreliable generated tests, and a rigorous empirical study of harness–model interactions. The [research prospects chapter](08_research_prospects.md) gives hypotheses, nearest prior art, experiments and failure conditions for ten directions.

A convincing paper needs a controlled baseline, equal-budget comparisons, ablations, an untouched external evaluation set, repository-aware uncertainty, honest exposure accounting and released artifacts. The public challenge is useful development data; once it influences system choices, it is not an untouched research holdout. A competition win strengthens relevance but cannot replace this design.

## Immediate execution sequence

1. Resolve model endpoint integration and run organizer-supported harness checks without exposing oracle artifacts to the solver.
2. Establish baseline behavior, cost and failure categories on external pilot tasks, then permitted public development runs.
3. Test evidence tracking and selective validation separately, then together.
4. Verify transfer with repository/language holdouts and tool degradation before adding search complexity.
5. Freeze the system, preserve genuine Harbor jobs, and submit according to the actual phase rules.
6. Execute the confirmatory research design separately and write only claims supported by those results.

The [experiment plan](07_experiment_plan_and_decision_gates.md) sets out phases, comparisons, promotion/stop gates and resource scenarios. The [implementation blueprint](10_implementation_blueprint.md) specifies data boundaries, state records, controller behavior, timeouts, logging and templates.

## What remains deliberately unclaimed

We have not selected a proven best model for MERA, run a benchmark, spent an experiment budget, rented hardware, contacted organizers or submitted a result. Published numbers remain author-reported. Some papers received targeted full-text reading and others abstract-level triage; those distinctions are explicit. The archived library and bibliography are the starting evidence base for implementation and later updates, not a certification that every paper is correct.
