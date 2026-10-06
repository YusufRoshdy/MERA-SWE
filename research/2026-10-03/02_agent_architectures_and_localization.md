# Agent architectures, repository understanding, and localization

Research snapshot: **2026-10-03**. This chapter covers the agent harness and its information gathering, from early repository repair systems to work released in September 2026. It separates reported findings from proposed experiments. No MERA gold patch, injected evaluation test, task-specific fix, or example submission was inspected. No benchmark or model API experiment was run.

The strongest practical starting point is a **small, observable terminal agent with an optional, language-aware retrieval layer, a bounded reproduction loop, and explicit validation state**. Complexity should earn its place in controlled experiments. A large team of agents, a code graph, and a long prompt are independent design choices, not a package that must be adopted together. This recommendation is our synthesis, not an experimentally established MERA result.

The official starter has Go, Python, and PHP tasks; the competition's later stages add languages. Therefore, a method that is excellent on Python but cannot inspect an unfamiliar language is a fragile competition strategy. The parent rules chapter documents the authoritative stage dates and submission constraints. The recommendations here assume one submitted patch per task attempt and no access to hidden tests. Internal branching and multiple candidate generation must follow the organizer's interpretation of a single attempt; they are not assumed automatically permitted.

## 1. What the literature actually establishes

Historical scores below describe the specified publication and experiment. They are **not a ranking of today's implementations**. Changes in models, task subsets, tests, budgets, internal sampling, and evaluation procedures prevent straightforward comparison.

| System or family | Verified contribution | Evidence and comparability caveat | Decision for MERA |
| --- | --- | --- | --- |
| [SWE-agent](https://arxiv.org/html/2405.15793v3) | Specialized search, viewing, editing, and feedback interfaces | GPT-4 Turbo: 12.47% on full SWE-bench; 18% on Lite. Interface ablations belong to that model era. | Keep bounded outputs, explicit file locations, and reliable edits; re-test whether custom tools beat shell use. |
| [mini-SWE-agent](https://github.com/SWE-agent/mini-swe-agent) | Minimal shell-only loop, independent command execution, linear history | Current repository documentation; headline repository scores are not a controlled architecture comparison. | Primary reproducible baseline and likely implementation substrate. |
| [Agentless](https://arxiv.org/html/2407.01489v2) | Fixed localization, repair, and validation pipeline | 32% on SWE-bench Lite with internal patch sampling and selection; not one raw completion. | Strong interpretable comparator, plus reusable localization and validation modules. |
| [OpenHands](https://arxiv.org/html/2407.16741v2) | General action/event framework, sandbox runtime, agent delegation | Platform paper covers 15 benchmarks; one platform name does not specify one agent configuration. | Useful alternative harness and SDK, especially when tool integration outweighs setup complexity. |
| [CodeAct](https://arxiv.org/abs/2402.01030) | Executable code as a compositional action interface | Original experiments include API-Bank and agent tasks, not a MERA-like multilingual repair comparison. | Architectural rationale for powerful execution tools; not evidence that Python actions win this competition. |
| [Aider](https://aider.chat/docs/repomap.html) | Token-budgeted repository map with ranked symbols/dependencies | Product documentation; its editing benchmarks do not establish repository-issue success. | Practical source of map and edit-format ideas. |
| [AutoCodeRover](https://arxiv.org/html/2404.05427v3) | Program-structure search and iterative context gathering | 19% Lite pass@1; 26% pass@3. Its SBFL experiment separately supplies developer tests. | Borrow structured search; do not reproduce privileged test access. |
| [CodeR](https://arxiv.org/html/2406.01304v1) | Task graph with specialized reproduction, localization, editing, verification roles | 28.33% Lite, one final submission per issue; internal workflow differs from simple one-shot generation. | Useful finite-state workflow reference. |
| [MAGIS](https://arxiv.org/html/2403.17927v2) | Manager, repository custodian, developers, and QA | 13.94% on a 25% SWE-bench subset; §4.1 provides files needing modification. | Study decomposition and review, not its headline as end-to-end localization evidence. |
| [RepoGraph](https://arxiv.org/abs/2410.14684) | Repository graph as a plug-in to repair methods | SWE-bench plus CrossCodeEval; completion evidence is distinct from repair evidence. | Add a graph as a replaceable context provider, not a rewrite of the solver. |
| [LocAgent](https://arxiv.org/html/2503.09089v2) | Typed code graph plus search, entity retrieval, and traversal | File/module/function top-k localization; headline downstream improvement includes pass@10. | Most useful graph-tool design reference; language adaptation is real work. |
| [OrcaLoca](https://arxiv.org/abs/2502.00350) | Prioritized exploration and distance-sensitive context pruning | 65.33% function match on Lite; +6.33 percentage points in a downstream repair integration. | Test search scheduling separately from graph construction. |
| [CoSIL](https://arxiv.org/html/2503.22424v1) | On-demand module/function graph exploration and pruning | Python implementation; top-1 localization and repair measures must be kept separate. | Good middle ground between full indexing and unconstrained browsing. |
| [RepoLens](https://arxiv.org/abs/2509.21427) | Semantic concerns grouping related code across locations | SWE-Lancer-Loc, 216 tasks; localization improvement is not a demonstrated MERA repair gain. | Interesting for scattered functionality; expensive whole-repository extraction is secondary. |
| [CodeScout](https://arxiv.org/html/2603.17829v1) | RL-trained code search through a terminal | Language-agnostic scaffold, but training extraction ignores non-Python files and excludes file creation/deletion tasks. | Optional specialist; require transfer evaluation before routing Go/PHP to it. |
| [SWE-Pruner](https://arxiv.org/abs/2601.16746) | Goal-conditioned neural selection of code lines | Reports 23–54% token reduction across agent settings; costs and quality depend on the setup. | Later optimization after measuring an actual context bottleneck. |
| [SWE-Pruner Pro](https://arxiv.org/abs/2607.18213) | Pruning head using a model's internal representations | Open-weight backbones; requires internals that closed APIs do not expose. | Research branch for self-hosted models, not an API-side drop-in. |
| [SWE-AGILE](https://arxiv.org/abs/2604.11716) | Recent detailed reasoning plus compressed historical digests | Trained small-model setting; not a direct instruction for opaque API reasoning state. | Adapt the public observation/state summary principle, without depending on hidden chain-of-thought. |
| [Evaluating AGENTS.md](https://arxiv.org/html/2602.11988v3) | Controlled evaluation of repository context files | Latest revision uses CTXbench, 138 Python tasks; context files did not generally improve success and added average inference cost. | Keep guidance short, factual, and measured. |
| [NanoHarness / Beyond the Model](https://arxiv.org/html/2609.32459v1) | Separates harness, model, and task effects | September 2026 preprint; component experiments use ProgramBench, not MERA. | Strong motivation for model×harness ablations; no universal complexity claim. |

### Critical reading corrections

**Oracle information changes the question.** MAGIS's evaluation supplies target files; AutoCodeRover's SBFL variant supplies the task's developer-written tests. Neither protocol is a legal blueprint for using MERA's hidden assets. We can test the underlying ideas using only repository tests present at the base snapshot and reproductions generated from the issue. These are different experiments and must be reported as such. [MAGIS §4.1](https://arxiv.org/html/2403.17927v2), [AutoCodeRover §6.2](https://arxiv.org/html/2404.05427v3).

**Localization accuracy is not repair success.** A top-10 list may contain a maintainer-edited function without enough context to repair it. Conversely, a correct alternative implementation may edit a different function. Evaluate localization as a diagnostic and evaluate selected-patch correctness independently. This is particularly important when interpreting LocAgent, OrcaLoca, CoSIL, and CodeScout.

**Modern minimal agents do not invalidate early interface results.** Models trained on shell interaction may need less handcrafted scaffolding. The relevant question is the incremental benefit under the actual model, prompt, tool budget, and language—not whether one 2024 or 2026 system has a higher unrelated score. The recent harness study directly motivates this interaction view. [Beyond the Model](https://arxiv.org/html/2609.32459v1).

**Language-neutral tools do not prove language-neutral competence.** A bash interface runs in any repository, but trained policies, parsers, symbol labels, code embeddings, and reproduction habits can remain Python-biased. Separate interface portability, implementation support, and measured behavioral transfer in every experiment.

## 2. Architecture choices we can actually implement

The following are proposed designs and engineering estimates. Effort assumes one experienced implementer, a working Harbor adapter, and available model access; it excludes the time to run experiments and resolve environment failures.

| Variant | Control flow | Approximate implementation effort | Main advantage | Main failure mode |
| --- | --- | --- | --- | --- |
| A0: minimal terminal | Observe → command → observe until finish | 0.5–2 days to configure/instrument | Few dependencies; broad language coverage | Wandering, repeated reads, no reliable stopping policy |
| A1: terminal plus concise state | A0 with facts, hypotheses, tests, and remaining budget | 1–3 days | Recoverable context and auditable decisions | Summary loses an important negative result |
| A2: staged repair | Localize → reproduce → edit → validate, with bounded backward transitions | 2–5 days | Reproducible analysis of each stage | Premature stage lock-in |
| A3: retrieval-assisted terminal | A1 plus ranked symbols and optional graph neighbors | 3–7 days for basic multilingual support | Better starting context without taking away shell flexibility | Retrieval bias hides true cause |
| A4: two specialists and one editor | Read-only locator and test investigator → single writer → reviewer | 4–8 days | Independent evidence and controlled code ownership | Handoff omissions and extra inference cost |
| A5: adaptive controller | Route among retrieval/reproduction/repair based on observable state | 1–3 weeks | Spend work where uncertainty remains | Controller overfits the development tasks |
| A6: trained specialist architecture | Fine-tuned/RL localizer or pruner plus general repair model | Several weeks plus training resources | Potential cost and latency gains | Training contamination, language shift, deployment overhead |

The first meaningful competition comparison is **A0 versus A1 versus A3**, using the same backbone and budget. A2 is an essential controlled baseline for a paper. A4 should be added only if traces show distinct information-gathering bottlenecks. A5/A6 are research options, not prerequisites for competitive performance.

### Recommended first custom harness

1. Start with one generalist terminal agent and a plain, short task policy.
2. Detect repository language/build metadata from the base snapshot. Record commands and dependencies as observations; do not infer success from a manifest alone.
3. Create a small candidate list from exact issue identifiers, lexical search, and file structure. Expand one neighborhood if source references justify it.
4. Maintain two or three competing root-cause hypotheses until evidence distinguishes them. This is a public structured task state, not a request for hidden model reasoning.
5. Reproduce when feasible; otherwise explicitly record what cannot be reproduced and which public evidence supports the edit.
6. Apply localized edits with exact preconditions and inspect the resulting diff.
7. Run syntax/build checks and relevant base-snapshot tests. Choose more regression coverage according to remaining time and impact.
8. Before finishing, require the agent to identify the final patch, checks completed, checks not completed, and residual uncertainty. The controller checks artifact existence and process outcomes independently.

The harness should not require every task to produce a reproduction. An unreachable external service, unavailable optional dependency, or nondeterministic symptom can make reproduction consume the entire budget. Give reproduction a bounded effort and a documented escape path. The fallback is source-grounded repair with stronger focused review, not a claim that the bug was reproduced.

## 3. Repository information: the full design space

### 3.1 Cheap lexical retrieval

Start with issue terms that preserve discriminating information: exception names, exact messages, configuration keys, command flags, API names, and concrete filenames. Retrieve the matching declaration and a bounded neighborhood. Follow references only when they explain the observed behavior.

A robust implementation indexes content locally with no model call: tokenized path names, identifiers split at casing/underscores, comments, and strings. BM25 is a reasonable baseline, but exact-match features often deserve separate treatment because a unique error message is more informative than several common words. Keep source, tests, documentation, generated code, and vendored dependencies identifiable in metadata; do not erase an entire category on the assumption it is never useful.

Proposed retrieval fusion:

`score = exact_identifier_bonus + reciprocal_rank(lexical) + reciprocal_rank(path) + optional_reciprocal_rank(embedding)`

This is our proposed starting heuristic. The point of reciprocal ranks is to avoid pretending incomparable raw scores share a calibrated scale. Tune a very small number of weights on separate development data. Include a no-fusion baseline. Retain the retrieval provenance so a later reviewer can distinguish a direct symbol hit from a weak semantic neighbor.

Cheap retrieval is especially valuable as the fallback for unknown languages. It should remain functional when the parser, language server, embedding endpoint, or graph builder fails.

### 3.2 Hierarchical localization

Hierarchy reduces context by moving from directories/files to declarations and then edit spans. The danger is irreversible filtering: if the correct file disappears at the first stage, downstream reasoning cannot recover it. Our recommended adaptation uses an **escape hatch**: after repeated failed reproductions or failed hypothesis checks, broaden to a different file cluster and preserve the reason for revisiting the earlier decision.

Do not make “top three files” a universal constant. The adequate candidate set depends on uncertainty and dependency structure. A single precise error message may warrant a small set; an issue describing interaction between configuration, serialization, and runtime behavior may require several components. Measure localization recall against token cost on an external benchmark where gold annotations are permitted for evaluation, never by exposing challenge gold locations to the solver.

### 3.3 Syntax trees, symbols, and language servers

There are three useful capability levels:

| Level | Available information | Deployment consequence |
| --- | --- | --- |
| Parse-only | Declarations, spans, containment, literal imports | Usually cheap; works without full build dependencies; references remain approximate |
| Name-aware | Definition/reference resolution and import links | Language-specific setup; version and dependency sensitivity |
| Type/build-aware | Types, interface implementations, resolved calls, compiler diagnostics | Stronger semantics, but setup cost and incomplete build environments can dominate |

Start with parse-only structure and optionally enrich it. Keep edge confidence explicit: `syntactic`, `resolved`, `runtime_observed`, or `model_suggested`. A guessed call target should never appear indistinguishable from a compiler-resolved reference.

For Python, dynamic attributes, monkey-patching, decorators, and imports can defeat static reference resolution. For Go, interfaces, generated files, build tags, and multiple modules complicate naive graphs. For PHP, namespaces, Composer autoloading, traits, magic methods, framework conventions, and dynamic dispatch matter. These are engineering considerations; the cited localization papers do not establish equal effectiveness across these cases.

Aider's supported-language documentation explicitly includes Go, PHP, and Python repository-map support, making it a practical implementation reference. This supports tool availability, not a promise of correct semantic graphs or repair quality. [Supported languages](https://aider.chat/docs/languages.html).

### 3.4 Graph retrieval and traversal

A useful graph can begin with just containment and imports, then add definitions, invocations, inheritance/interface relations, and test-to-source links. Two design questions should be separated:

1. **Representation:** which nodes and edges exist, how accurate they are, how expensive they are to build, and whether they are refreshed after edits.
2. **Policy:** which neighborhood the agent explores, when it stops, what it retains, and when it changes its hypothesis.

A full graph can be correct yet irrelevant to the issue. A good traversal policy can also compensate for an incomplete graph by returning to source text. Provide the tool with bounded depth, a result cap, and edge types. Return identifiers, file spans, relation types, and a short source excerpt; let the agent request the original code.

Recommended ablation: lexical only → lexical plus containment/imports → lexical plus resolved relations → full graph plus traversal policy. Match the context budget. Otherwise, a result may reflect more code tokens rather than better structure.

Graph invalidation is part of correctness. After an edit, update affected file spans and dependent symbol records or mark them stale. Never use obsolete line numbers to edit code. An index version can be `(base_commit, working_tree_content_hash, parser_version)`; a source snippet additionally records its file hash.

### 3.5 Dense and semantic retrieval

Embeddings can bridge different wording between an issue and a function, but building a whole-repository index has an amortization question. For one task on one snapshot, indexing every function may cost more than bounded exploration. For repeated tasks on a legally reusable snapshot, caching becomes more attractive. Measure the cold-start and warm-cache cases separately.

A practical hybrid retrieves with lexical search first and embeds a limited candidate region, or maintains an offline index keyed to exact source hashes. Evaluate a reranker before adding a large generation step. It may be sufficient to reorder 20 candidate snippets instead of summarizing thousands of files.

Semantic summaries can invent obligations. Keep them as navigational aids with source pointers. A function summary saying “validates all inputs” is not evidence that every call path actually performs validation. When editing a boundary condition, the exact implementation, callers, and contract matter more than a fluent description.

### 3.6 Dynamic evidence and fault localization

Dynamic evidence includes stack traces, failing assertions, coverage, logs, input/output pairs, and controlled probes. The valid sources for MERA are the issue description, the repository snapshot, and tests/probes created during the attempt. The hidden verification suite is unavailable to the agent.

Spectrum-based fault localization is useful when there are trustworthy failing and passing runs. It becomes misleading if the “failing” run is an import error unrelated to the issue, or if a generated test asserts an invented specification. Record failure classification before computing suspiciousness. On Go/PHP/Python, coverage mechanisms and runtime overhead differ, so evaluate incremental benefit after successful reproduction rather than blindly enabling coverage on every task.

A compact execution-guided localizer should:

1. Confirm the reproduction reaches relevant project code.
2. Distinguish infrastructure failure from the target symptom.
3. Preserve a pre-edit reproduction result.
4. Gather a small trace/coverage slice if feasible.
5. Fuse dynamic evidence with lexical and structural candidates.
6. Test the hypothesis with a discriminating probe, not merely another broad run.

Runtime tracing changes performance and may perturb races. Use it selectively. A concurrency defect may need deterministic scheduling or repeated stress rather than a single line-coverage score. A parser or serializer defect may benefit more from a small input matrix.

### 3.7 Concern-level retrieval and causal hypotheses

For behavior spread across multiple files, a higher-level concern map can connect configuration, request handling, validation, and persistence. RepoLens is a relevant prior, but our low-cost variant would construct such a map **only for the issue's current candidate neighborhood**. Label every proposed connection with source evidence and uncertainty.

The research opportunity is not another ungrounded summary. It is measuring whether a compact, source-linked behavioral explanation helps a repairer find missing changes and prevent regressions. Test against the same snippets without the explanation, and against an equally long generic summary. This distinguishes better organization from merely adding context.

## 4. Context management without losing evidence

Maintain three stores: immutable tool outputs on disk; a compact current state visible to the model; and exact source snippets fetched on demand. The compact state should contain:

```text
Task and constraints
Repository snapshot / current patch identity
Observed symptom and reproduction status
Candidate locations with source pointers
Hypotheses: supported / contradicted / untested
Edits made and why
Checks: command, scope, result, duration, patch identity
Unresolved questions and next discriminating action
Remaining time / action / token budget
```

This template is a proposed design. It records observable evidence and decisions; it does not require access to private model reasoning. A model can produce a short decision summary that the controller validates against tool events.

Compression should preserve **negative evidence**. “Tried parser change; no effect on reproduction” is often more valuable than another copy of the parser source. Preserve exact error strings, configuration values, and the command that produced a diagnostic. For long command output, store all bytes and return a concise structured summary plus a local artifact path. The controller should separately record exit code, timeout, truncation, and process termination.

Consider context at two timescales: recent detailed observations needed for the next edit, and durable facts needed after a long detour. File contents become stale after modification; hypotheses and test results become stale when their relevant dependencies change. A good memory system invalidates obsolete claims rather than only shrinking text.

Do not assume compression saves money under every API. Prompt caching can make repeated prefixes cheaper, while changing the entire summary may reduce cache reuse. Compare billed tokens/cost, latency, and correctness together. Full history, deterministic truncation, source-linked state, and learned pruning are distinct conditions.

The 2026 context-file evaluation is a warning against filling the prompt with descriptions the agent can trivially discover. It does not imply ignoring genuine repository requirements. Preserve nonstandard commands and project conventions, and measure the impact of any added guidance. [Latest study](https://arxiv.org/html/2602.11988v3).

## 5. Multi-agent designs worth testing

Multi-agent systems offer two different benefits: **parallel information collection** and **independent criticism**. They also create context-transfer costs, correlated mistakes, and code-conflict risks. A team of identical models sharing the same initial hypothesis may have little useful diversity.

The best first decomposition is:

| Role | Input | Output | Permissions |
| --- | --- | --- | --- |
| Locator | Issue plus base repository | Ranked code locations, evidence, alternatives | Read-only source and bounded search |
| Reproduction investigator | Issue plus candidate APIs | Runnable public reproduction or reason it could not be established | Temporary probe creation and execution in isolation |
| Editor | Evidence bundle and source | One coherent patch | Sole source writer |
| Reviewer | Issue, patch, selected surrounding code, check results | Concrete counterexample or justified acceptance | Read-only; may propose focused checks |

Use structured handoffs. A report must name files/symbols, cite observed outputs, state unverified assumptions, and identify what would falsify its conclusion. Limit handoff length; attach raw artifacts by reference. A reviewer should not approve on style alone, and an editor should not rewrite merely to satisfy a vague critique.

For parallel work, use independent repository snapshots or worktrees and synchronize by patches. Shared mutable state can invalidate tests and produce nondeterministic conclusions. If the task has only 2 CPU cores, run read-only inference concurrently but schedule heavy builds/tests carefully. Parallel agents are not free parallel compute within a constrained container.

A useful comparison is one agent with two perspectives versus two separate agents with equal total budget. Otherwise, a multi-agent win may merely reflect twice the inference. Also compare a specialist with a short prompt against the same specialist with full conversation history. Independent review may improve when it does not inherit the editor's narrative.

Avoid building a manager that repeatedly asks every agent for a status report. The controller can read structured artifacts and trigger only the missing evidence. Role names are not capabilities; evaluate the outputs.

## 6. Combinations ranked for competition value

These rankings are our judgment before MERA experiments. The parent synthesis should revise them when actual runs exist.

| Priority | Combination | Why it is promising | Main ablation |
| --- | --- | --- | --- |
| P0 | Minimal terminal + model suited to the task + reliable environment | Establishes the strongest honest baseline quickly | Fixed harness across model choices |
| P0 | Terminal + bounded output + exact edits + explicit final checks | Reduces avoidable operational failure | Remove one intervention at a time |
| P1 | Lexical/symbol retrieval + adaptive neighborhood expansion | Low-cost localization with unknown-language fallback | Equal-budget shell-only search |
| P1 | Reproduction + focused regression + short reviewer | Targets incorrect assumptions and regressions | Review only, tests only, both |
| P1 | Compact state + source-hash invalidation | Helps long tasks retain evidence correctly | Full history and naive summary |
| P2 | Graph localization + terminal repair | Structured cross-file reasoning while preserving flexibility | Same code snippets without graph edges |
| P2 | Read-only locator + single writer + independent reviewer | Useful decomposition with controlled mutation | Single agent at same total budget |
| P2 | Cheap localizer + stronger repair model | Potentially lowers cost with little solve-rate loss | Strong model for both roles |
| P3 | Concern map + graph + dynamic trace | Rich evidence for interaction bugs | Pairwise component removals |
| P3 | Learned pruner/localizer + self-hosted model | Cost-sensitive research and reproducibility | Base model with identical tool budget |

A combination should earn promotion by improving selected-patch success under matched resources, or by preserving success while reducing cost/latency. “More accurate localization” alone is an intermediate result. “More tests executed” alone is not a success criterion either.

## 7. Cross-language implementation plan

Use a capability registry, not hardcoded Python assumptions:

```text
LanguageAdapter:
  detect(snapshot) -> confidence and project roots
  enumerate_sources() -> files with language and generated/vendor flags
  extract_symbols(file) -> spans and stable names, or unsupported
  syntax_check(changed_files) -> structured result
  discover_public_tests() -> commands with evidence and scope
  focused_test_selection(changes, available_tests) -> proposed commands
  trace_or_coverage(command) -> optional dynamic evidence
```

The controller decides whether a capability is available. A missing parser returns `unsupported`, not an empty graph that looks authoritative. Build/test commands come from the checked-out repository's documented configuration and observed behavior. Do not install the latest toolchain reflexively if the project pins an older version.

For unknown languages, the minimum working path is file enumeration, exact search, bounded reads, file-safe edits, and shell execution. Optional tools are progressively enabled after a quick capability check. This avoids a failure where the custom harness cannot even start because its preferred parser is unavailable.

Dependency and service setup can consume more time than code modification. Track environment diagnostics separately from solver diagnostics. If a focused test fails before loading any changed code, report that accurately and avoid interpreting it as patch invalidity. Conversely, a green command that ran zero tests is not validation.

Package helper tools into the permitted environment beforehand. Network constraints may prevent downloading a parser or embedding model during a private attempt. Cache only allowed tools and permitted source-derived data; never cache task gold patches or injected evaluation results as retrieval input.

## 8. Research prospects with publishable claims

### R1: Graceful transfer of localization across languages

**Question:** Does a capability-aware localizer retain repair effectiveness when language-specific structure is missing?

**Proposed method:** Combine lexical evidence, optional parse/resolve edges, and explicit uncertainty. Dynamically choose between graph traversal and raw-source exploration. Expose the same output schema regardless of language.

**Novelty test:** Compare with LocAgent-style graph use, CoSIL-style on-demand search, terminal-only localization, and a simple hierarchical baseline. The contribution must be the transfer mechanism and its evidence, not merely porting a parser.

**Evaluation:** Hold out an entire language during tuning. Measure end-to-end selected-patch success, localization diagnostics on permitted external data, cold-start indexing time, unsupported-capability frequency, and error-recovery rate. Keep the repair model fixed. Include tasks involving dynamic dispatch and build-specific source visibility.

**Failure that would disprove the idea:** The generic fallback performs as well without the controller, or performance gains vanish once context/token budgets are matched.

### R2: Evidence-preserving memory for repair trajectories

**Question:** Which context elements must survive compression for repair to remain reliable?

**Proposed method:** Store public facts, contradictory evidence, source hashes, and test results linked to patch identity. Invalidate stale conclusions after edits. Compare with plain summarization and full history.

**Novelty test:** Existing pruning and dynamic-context work already exists. The distinct claim should concern the correctness and causal value of retained evidence, especially negative results and stale-test detection.

**Evaluation:** Long trajectories, repeated reads, hypothesis revisits, validation mistakes, and selected-patch success. Include controlled removal of negative evidence and controlled stale-source injections in an external evaluation harness. Measure billed cost and cache effects.

**Failure condition:** Structured memory adds overhead without reducing repeated work or harmful stale beliefs.

### R3: When specialist agents help

**Question:** Under what observable task conditions does independent localization or review outperform a single solver?

**Proposed method:** Trigger specialists only for unresolved ambiguity, multi-file dependencies, or unsupported assumptions. Keep one source writer. Route based on source-visible features and trace state, not known outcomes.

**Evaluation:** Equal-budget comparisons across model strengths, languages, repository sizes, and task categories. Use a factorial subset: single agent / locator / reviewer / both. Measure unique useful evidence, handoff omission, wrong-review reversals, and wall time.

**Novelty test:** MAGIS, CodeR, and NanoHarness already establish related designs. A useful paper needs a mechanism or reproducible interaction finding, not another role-play framework.

### R4: Localization quality beyond maintainer patch overlap

**Question:** Does context support a correct repair, including alternative implementations, even when it misses the exact maintainer edit?

**Proposed evaluation:** On external tasks, compare top-k patch-location overlap with whether a fixed repairer succeeds from the supplied context and whether independent review judges the context sufficient. Include valid alternative patches.

**Contribution:** Explain mismatches between localization metrics and actual repair outcomes. This could be a strong empirical paper even if a new localization algorithm produces a small gain.

**Risk:** Semantic adjudication is expensive and imperfect. Use multiple reviewers, published criteria, and executable checks, and report disagreement rather than turning a single judgment into ground truth.

### R5: Cost-aware retrieval under cold-start constraints

**Question:** When does pre-indexing pay for itself in a one-hour attempt with an unfamiliar repository?

**Proposed method:** Predict whether lexical search, partial indexing, or whole-repository indexing is worth the remaining time. The prediction uses repository size and observed search dispersion.

**Evaluation:** Cold and warm starts separately; total time/cost including embeddings, parsing, compression, and indexing. Use a fixed final repair model and report the accuracy-cost frontier. A retrieval method that saves prompt tokens but spends minutes on unavailable dependencies should lose under the competition objective.

## 9. Essential experiments and observability

Start with a small preregistered experiment matrix rather than testing every Cartesian product. Use externally sourced development tasks where repeated runs are allowed, then use the public challenge as the rules permit. Keep the private evaluation untouched until its permitted submissions.

| Experiment | Fixed factors | Variable | Primary outcome |
| --- | --- | --- | --- |
| E1 | Model, prompt intent, time budget | Minimal versus structured tool interface | Selected-patch success and operational failures |
| E2 | Model, context budget, repair stage | Lexical / hierarchy / graph / hybrid | Repair success plus localization diagnostics |
| E3 | Model, total token/time budget | Single / locator / reviewer / both | Net solve gain and harmful interventions |
| E4 | Model, task set | Full history / summary / evidence state | Solve rate, repeat work, stale-evidence errors |
| E5 | Controller trained without one language | Held-out language | Transfer loss and fallback behavior |
| E6 | Retrieval method and query | Cold / warm cache | Total latency and cost, not inference-only cost |

Record source-visible task attributes, model and harness versions, exact tools, source snapshot, tool failures, retrieval candidates, selected context, patch identity, test scope, command duration, truncated outputs, and termination reason. Keep every prompt/template version. Distinguish inference failure, infrastructure failure, localization failure, specification error, editing failure, and regression.

Small challenge sets produce unstable estimates. Analyze paired outcomes and uncertainty, avoid treating tasks from the same repository as independent evidence of broad transfer, and preserve per-language results. Final score is an important competition outcome, but a paper should also explain where the method helps and fails.

## 10. Implementation sources and license status

Verified on 2026-10-03 from primary repository metadata or license files. This is a source identification record, not legal advice. Pin the exact revision before incorporating code; package/model dependencies can have separate licenses.

| Component | Verified license/status | Reuse implication |
| --- | --- | --- |
| [mini-SWE-agent](https://github.com/SWE-agent/mini-swe-agent) | MIT displayed in repository | Practical baseline substrate |
| [SWE-agent](https://github.com/SWE-agent/SWE-agent) | MIT | Good interface/trajectory reference |
| [Agentless](https://github.com/OpenAutoCoder/Agentless/blob/main/LICENSE) | MIT | Reusable pipeline reference |
| [OpenHands](https://github.com/OpenHands/OpenHands/blob/main/LICENSE) | MIT for repository license inspected | Verify chosen SDK/runtime packages and pinned release separately |
| [Aider](https://github.com/Aider-AI/aider/blob/main/LICENSE.txt) | Apache-2.0 | Repo-map/editing implementation reference |
| [LocAgent](https://github.com/gersteinlab/LocAgent/blob/master/LICENSE) | Apache-2.0 | Graph-tool reference; confirm transitive parser/model terms |
| [CodeScout](https://github.com/OpenHands/codescout/blob/main/LICENSE.md) | MIT for code | Check model/data licenses separately |
| [AutoCodeRover current main](https://raw.githubusercontent.com/AutoCodeRoverSG/auto-code-rover/main/LICENSE) | SONAR Source-Available License v1.0 | Do not label current code permissive open source; review terms or independently implement paper ideas |
| CodeR, MAGIS, RepoGraph, OrcaLoca, CoSIL, RepoLens, SWE-Pruner variants, SWE-AGILE, NanoHarness | Exact code/model licensing not verified in this pass | No blanket reuse claim |

## 11. What to do first

The first implementation should establish a trustworthy minimal baseline, add a compact evidence state, and add multilingual lexical/symbol retrieval with a guaranteed shell fallback. Then measure focused reproduction and independent review. Graphs, trained specialists, and adaptive routing come after a trace analysis identifies the bottleneck they would solve.

This chapter deliberately avoids forecasting a winning score. The evidence supports a portfolio of testable mechanisms. Winning depends on which mechanisms transfer to fresh tasks and languages under the actual rules, model access, and execution budget.

The companion [reading log](reading_logs/architectures.md) records reading depth, limitations, and experimental ideas per source. [Structured sources](sources/architectures.json) provide stable identifiers and archived-paper metadata.
