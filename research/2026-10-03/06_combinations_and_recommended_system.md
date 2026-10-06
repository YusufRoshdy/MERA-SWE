# Combinations and recommended system

All rankings in this chapter are **our engineering judgments**, not measured MERA results. The recommendation is to establish a strong, simple, instrumented solver first, then add only components that earn their cost on disjoint development tasks. The surveyed methods and evidence are in [architectures](02_agent_architectures_and_localization.md), [verification](03_verification_search_and_ensembles.md), and [training](04_training_data_and_models.md).

## 1. Recommended first competitive system

Use a terminal-capable agent with a competent repository-repair model, one continuous task trajectory, a compact record of observed evidence, and a language adapter discovered from repository files. Give it bounded code navigation, focused execution feedback, small justified edits, and a protected final validation period. Preserve every action and result. This is a proposed system, not an implemented benchmark winner.

Why start here:

- It provides a clean measurement of model, scaffold, infrastructure, localization and verification failures.
- It works when a language-specific graph extractor is unavailable.
- It fits the most conservative interpretation of one attempt per task.
- It supports additional tools without committing to a complicated orchestration system.
- It can be evaluated by removing one component at a time.

The strategy is **sequential investment**: make the basic system reliable, identify a reproducible failure mechanism, test the smallest intervention for that mechanism, then combine successful interventions. A kitchen-sink ensemble obscures both attribution and failure diagnosis.

```mermaid
flowchart TD
    A[Issue and frozen repository] --> B[Discover language, build and tests]
    B --> C[Search symptoms and symbols]
    C --> D[Evidence record and competing explanations]
    D --> E[Choose useful inspection or execution]
    E --> F[Edit one evolving patch]
    F --> G[Focused validation and regression checks]
    G --> H{Unresolved evidence and budget?}
    H -->|Yes| D
    H -->|No| I[Inspect final diff and provenance]
    I --> J[One final patch collected by Harbor]
```

## 2. System variants, ranked for development

| Variant | Ingredients | Main expected benefit | Main failure mode | First priority | Competition status |
|---|---|---|---|---|---|
| A: reliable minimal solver | Terminal agent + good model + strict logs + budget management | Avoids operational loss, portable baseline | Weak search or incomplete requirements | Essential | Conservative single trajectory |
| B: grounded solver | A + issue-to-code evidence record + targeted retrieval | Reduces unsupported assumptions and stale context | Summary overhead, wrong evidence linking | High | Conservative if within same trajectory |
| C: adaptive validation | B + tests chosen for uncertainty/changed behavior | Spends runtime on informative checks | Wrong generated oracles; delayed coding | High if failures justify | Conservative with ordinary available tests |
| D: hybrid navigation | B + symbols/AST/call graph when reliable | Finds cross-file dependencies | Incomplete dynamic-language graphs | Medium | Conservative |
| E: independent critique | B/C + read-only reviewer of specification and diff | Finds semantic omissions and regressions | Shared misconception; extra latency | Medium | Can use the same model within the ongoing trial; distinguish from independent solver branches |
| F: routed models | A/B + predeclared language/task complexity routing | Better capability/cost fit | Router overfits tiny sample; model drift | Medium | Ordinary model choice before each public trial; confirm private execution arrangements |
| G: diverse candidate selection | Independent localized hypotheses + execution-based ranking | Recovers complementary repairs | Selection bottleneck, expensive search | Research first | Conditional internal-search permission |
| H: paired test/edit trajectories | CodeMonkeys-like co-evolution + candidate selection | Improves candidate coverage and discrimination | Mutual overfitting of patch and tests | Research first | Conditional |
| I: tree search | MCTS + action-state reward + rollback | Escapes early wrong diagnoses | Cost dominated by low-quality state values | Later | Conditional |
| J: learned specialist | SFT/adapter + general model fallback | Efficient handling of recurring failure classes | Data quality and language shift | Later | Training/data/model rules apply |
| K: end-to-end RL agent | Synthetic environments + long-horizon RL | Learns useful tool sequences | Large cost, reward gaming, uncertain transfer | Long-term | Separate training research |

Priority is conditional on observed failures. If most errors are parsing API outputs, no sophisticated patch ranker is the next useful step. If code is consistently localized but under-specified behavior is missed, investing in more retrieval is also misplaced.

## 3. High-value combinations to test

### 3.1 Grounded localization + compact persistent evidence + single trajectory

Retrieve candidate symbols using issue strings, stack traces and repository search. Expand only relevant definitions/callers and nearby tests. Record a short structured entry for each claim: observation, location, source version, uncertainty, and a possible falsifying check. Refresh entries when edited code invalidates them.

**Hypothesis:** a small, versioned evidence record preserves useful facts across long trajectories better than a prose summary or an unbounded transcript. The underlying problem connects to [TrajSpec](https://arxiv.org/abs/2607.07882), but our conservative competition version gathers evidence inside the current trial rather than performing the paper's separate exploratory repair run.

**Ablation:** identical token and wall-time caps; compare transcript only, generic summary, structured evidence, and structured evidence with invalidation. Measure final resolution, unsupported claims, repeated searches, and incorrect reuse after edits.

### 3.2 Hypothesis disagreement + targeted tests + minimal justified change

Maintain two plausible explanations when the issue is ambiguous. Choose a test or inspection that separates them. Treat a generated check as valid bug-reproduction evidence only when its intended behavior is grounded and it fails for the relevant reason before the repair. Passing observations and unsuccessful reproduction work can still yield useful diagnostic information. Record setup failure separately. After editing, validate neighboring supported behaviors, not merely the original input.

**Hypothesis:** resolving a particular uncertainty is more useful than imposing a fixed quota of generated tests. This is deliberately compatible with negative evidence about indiscriminate test generation in the [verification review](03_verification_search_and_ensembles.md).

**Ablation:** no test guidance, fixed test quota, reproduce-first, and uncertainty-directed validation at equal total budget. Include bugs with no affordable reproduction. Do not force the agent to burn its entire budget constructing an environment-heavy test.

### 3.3 Language-neutral control + optional language-specific capabilities

The controller should operate on concepts shared by languages: files, symbols, callers, state, input/output, error conditions, build diagnostics, tests, diff and resource budget. Plugins expose richer capabilities only when available. If a parser fails, the agent retains terminal search and file reading.

**Hypothesis:** capability discovery and explicit fallback generalize better to the hidden languages than a hard-coded three-language workflow. Do not equate a terminal interface with proven multilingual model competence. Some language-neutral scaffolds were trained or evaluated predominantly on Python.

**Ablation:** fixed workflow, broad language-specific skill injection, capability-discovered adapter, and adapter with fallback removed. Evaluate leave-one-language-out and unseen build systems; preserve common task/time budgets.

### 3.4 Model routing + fixed evidence protocol

Use observable pre-solve features such as language, issue length, project scale, available test infrastructure and known model support. Choosing one model before each public trial is compatible with the stated Stage I freedom to choose models/harnesses; confirm the private execution arrangement. Keep routing policy fixed before private evaluation. A stronger model can also be assigned from the beginning to difficult classes rather than taking over after an unsuccessful independent solve.

**Hypothesis:** routing captures model complementarity at lower cost than a committee on every issue. Start with interpretable rules; a learned router trained on dozens of public tasks is likely unstable.

**Controls:** best single model at equal total cost, random routing with the same mixture, language-only routing, richer routing. Report the oracle routing ceiling only as a diagnostic upper bound that is unavailable at deployment.

### 3.5 Diverse candidate generation + behavior-based selection

Conditional on organizer permission, diversity should come from genuinely different fault hypotheses, localization paths, model families or edit scopes. Sampling near-identical text is not useful diversity. Normalize patch identities and group equivalent changes before ranking.

**Hypothesis:** modest candidate diversity with a good selector can beat a large population with weak selection. The selector must use only allowed code/tests and learned signals from disjoint data. A hidden verifier is never a search oracle.

**Controls:** random candidate, first candidate, model vote, execution-only ranker, combined calibrated ranker. Hold candidate set fixed to isolate selection; hold selector fixed to isolate diversity. Report selection regret relative to offline candidate coverage, clearly labeling that coverage as oracle diagnostic information.

### 3.6 Small learned verifier + strong generator

Train a ranker or localizer on separate repositories before training a full agent. Inputs should be evidence available during solving, not gold-derived target locations. Labels may come from external training verifiers but their artifacts must not appear in inference context.

**Hypothesis:** a specialist improves the component with the clearest error signal and lower data requirement. Risk: a learned ranker recognizes benchmark styles rather than correctness. Test language and repository holdouts and compare to simple executable checks.

### 3.7 Curriculum from failures + selective skill retrieval

Use development trajectories to identify failure classes, then synthesize external tasks targeting those classes. Store general procedures with applicability conditions. Keep raw private-task patches and verifier observations out of reusable memory unless expressly permitted. [Socratic-SWE](https://arxiv.org/abs/2606.07412) motivates trace-driven curricula, but that is distinct from injecting a large library of skill documents at inference time.

**Hypothesis:** selective, version-aware procedures help rare tool or semantic failures. [SWE-Skills-Bench](https://arxiv.org/abs/2603.15401) gives reason to test that assumption rather than assume all skill injection helps; its preliminary setting also has substantial ceiling effects and is not MERA repair.

## 4. Combinations likely to disappoint

| Combination | Why it can fail | Better experiment |
|---|---|---|
| Same model, same prompt, many role names | Correlated mistakes with coordination overhead | Change evidence access or hypothesis, then measure unique successes |
| Full repo dump + every skill + long chain of discussion | Relevant constraints get buried; token cost increases | Bounded retrieval with measured context retention |
| Patch generator and test generator share the proposed implementation too early | Tests confirm the patch's mistake | Derive expected behavior before revealing candidate edits |
| Heavy static graph + reflection-heavy PHP/Python | Missing dynamic edges appear authoritative | Mark coverage limits and preserve text/runtime fallback |
| Many candidates + verbal confidence ranking | Confident wrong patches win | Execution and calibrated independent evidence |
| Training on all public tasks + claiming fresh generalization | Development contamination and tiny sample | Use separate training corpora and explicit held-out evaluation |
| Stronger reasoning budget + uncontrolled tool latency | Budget expires before validation | Budget the whole trajectory, reserve completion time |
| Smaller patch as absolute criterion | Real fixes may require several coordinated changes | Penalize unsupported scope, not legitimate multi-file repair |
| Test suite pass as absolute semantic proof | Tests may be incomplete or incorrectly specified | Separate benchmark resolution from independent correctness audit |

## 5. Candidate ranking without fictional certainty

For research variants, use a transparent multi-stage decision rather than an unexplained scalar:

1. Reject patches that do not apply, do not parse/build when the baseline does, or violate task boundaries.
2. Flag any demonstrated regression on stable, relevant pre-existing behavior.
3. Check the reproduction and requirement-derived assertions, recording oracle provenance.
4. Assess uncovered issue requirements and changed APIs.
5. Use model judgment and patch scope as secondary evidence.
6. If evidence ties, prefer the simpler well-supported hypothesis, not arbitrary confidence.

A weighted score can later be learned on development data. Do not invent weights and describe them as calibrated. A majority of generated tests can agree on the same wrong expectation; test count is not independent evidence count.

## 6. Cost and selection economics

The useful quantity is expected **additional resolved tasks per unit of total cost**, including model calls, orchestration, builds, test runtime, failed requests and development time. A cheap model making ten expensive mistakes may cost more than a strong model resolving a task directly. Conversely, an expensive model may add nothing on simple issues.

Let `C = C_model + C_compute + C_storage + C_engineering` and compare paired improvement `ΔR` against `ΔC`. Track both money and wall time. A method dominated on both resolution and cost should be removed unless it has a distinct transfer or publication purpose. Historical paper dollar amounts are evidence about their experiments, not current provider quotes.

The initial winning bet is **A → B → C**, followed by **D/E/F only if the failure analysis supports them**. Keep **G/H/I** as explicit permission-dependent branches and **J/K** as separately budgeted training research. This ordering provides a credible baseline quickly and preserves a clear path to a scientific contribution.
