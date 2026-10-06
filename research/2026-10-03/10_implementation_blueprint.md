# Implementation blueprint for the first research prototype

This chapter specifies the proposed prototype. It does **not** claim an agent has been implemented or validated. Keep research artifacts outside the official starter checkout. Preserve the pinned upstream package and implement custom components in a separate project or package when experimentation begins.

## 1. Components and boundaries

| Component | Inputs | Outputs | Forbidden shortcut |
|---|---|---|---|
| Task launcher | Allowed issue, repository snapshot, frozen configuration | Isolated trial and resource budget | Mounting the entire challenge package into solver context |
| Capability discovery | Manifests, available binaries, repository docs | Language/test/build capabilities with confidence | Reading official evaluation test config |
| Navigator | Issue terms, paths, symbols | Bounded code excerpts and provenance | Fetching task fix PR or post-fix code |
| Evidence store | Observations, issue statements, code version | Supported/uncertain/stale claims | Treating model prose as observed fact |
| Controller | Evidence and remaining resources | Next permitted action | Querying hidden verifier during solving |
| Editor | Proposed source change | One evolving working tree | Altering original tests to obtain success |
| Local validator | Available tests and grounded new checks | Typed outcomes, timings, logs | Treating setup failure as bug reproduction |
| Completion checker | Final source diff and trace | Finalization decision | Manually changing rewards or cherry-picking jobs |
| Offline evaluator | Saved external research runs | Paired metrics and diagnostic annotations | Feeding final holdout labels back into the same evaluation |

The model sees only the task's permitted working environment and tools. Host-side experiment management may know task IDs and metadata; that does not mean the agent should receive task-specific gold-derived features. Oracle smoke checks and final evaluators must be separated from solver-accessible storage.

## 2. Evidence record

Use the provided [evidence template](templates/evidence_record.json) as a design starting point. Each record should include:

- A requirement or hypothesis in plain language.
- Its origin: explicit issue statement, observed code, runtime output, repository documentation, or inference.
- Exact source path/symbol/line or tool-event reference and a content/version hash.
- Whether the claim is observed, inferred, contradicted, unresolved, or stale.
- Preconditions: configuration, platform, input class and dependencies.
- A check that would falsify it and the estimated cost of that check.
- Which current edits depend on it and what would invalidate it.

Do not require the model to emit lengthy private reasoning. Observable claims, short rationales, actions and tool results are sufficient for experimental analysis. Preserve raw tool output in logs and keep model context concise. Evidence hashes enable stale-result detection only if the controller enforces it. Reuse requires compatible working-tree content (not merely Git HEAD), probe content, command, toolchain/dependencies, configuration and relevant environment/seed; otherwise revalidate or mark the evidence stale.

## 3. Controller pseudocode

```text
initialize one trial, immutable configuration, deadline, original snapshot
discover available capabilities using repository-local information
initialize issue requirements and an empty evidence store
while enough time remains to finish safely:
    refresh observations affected by source/tool/environment changes
    identify the most consequential unresolved claim
    choose inspect, execute, edit, or finish using the frozen policy
    execute the action with a bounded timeout and output limit
    record input state, action, typed result, cost and new state
    distinguish setup/tool failures from behavioral evidence
    detect repeated actions with unchanged inputs and no new information
    revise diagnosis if evidence contradicts it
    validate small edits promptly when affordable
inspect the actual final diff and remaining unsupported requirements
finish the agent phase; allow Harbor to collect and verify
```

The initial policy should be readable and deterministic given its evidence categories, apart from model outputs. A learned action policy comes later. Freeze any language or model routing before evaluation. A controller that secretly chooses based on the official task's answer is not a valid method.

## 4. Time budget design

Every action receives a timeout bounded by the remaining agent time minus a finalization reserve. For a 3,600-second task, an initial experimental policy might reserve the final 10–15% for focused checks, diff inspection and completion. This is a proposed tuning range, not an empirically optimal ratio or an official rule.

Measure time spent in setup, model calls, code navigation, builds, tests, editing and overhead. Long-running tests should be selected based on remaining time and relevance. Cancellation must be logged. A timeout is not a passing result. Do not kill the official verifier or change its limits to improve reported scores.

A useful stopping policy asks whether another action has a realistic chance to change the patch or resolve an important uncertainty. It should not stop merely because the model says “confident.” Keep a final patch available as time runs down; avoid ending with partially applied edits. Apply edits atomically where feasible. On tool timeout, cancel and reap only the agent-owned process group and await completion before hashing state, editing again or finalizing; an orphaned descendant must not keep mutating files during collection. Never terminate the official verifier through this mechanism.

## 5. Portable language adapters

These are generic design examples. The actual repository's pinned versions and commands take precedence.

| Concern | Go | Python | PHP | Unknown language |
|---|---|---|---|---|
| Discover project | `go.mod`, workspace/module layout | `pyproject.toml`, setup metadata, tox/config | `composer.json`, lockfile, PHPUnit/Pest config | Inspect manifests and repository instructions |
| First navigation | Symbols, package references, interfaces | Definitions/imports and dynamic call sites | Namespaces/classes, autoloading, traits | Text search and explicit file reads |
| Syntax/build evidence | Package compilation and diagnostics | Parse/import/type checks where supported | PHP syntax and installed analyzer | Available compiler/parser discovered at runtime |
| Focused checks | Relevant package/test selection | Relevant pytest/unittest target | Relevant installed test runner/filter | Repository-documented local test command |
| Semantic risks | Zero values, nil interfaces, error handling, concurrency | Mutability, dispatch, version behavior, import side effects | Coercion, null/missing distinction, magic methods, framework hooks | Ask what state/input/API properties the change affects |
| Fallback | Terminal and direct source inspection | Same | Same | Same |

Do not add new dependencies simply because an adapter expects them. Use existing capabilities where possible; network/package installation must respect the allowed route. Record unavailable tools as unavailable, not as an empty successful analysis.

## 6. Validation outcome taxonomy

Return structured outcomes: `pass`, `behavior_fail`, `build_fail`, `setup_fail`, `timeout`, `flaky_suspected`, `unsupported`, `inconclusive`. Include command, working directory, source hash, environment fingerprint, elapsed time, exit code and relevant output. A generated test also requires an expectation provenance field.

For reproduction, compare the same check on the original and edited source when feasible. A valid failing-before/passing-after pattern is useful evidence only when the before failure matches the issue, the expected behavior is supported, and no setup difference explains the change. The original faulty program is not a universal oracle for inputs affected by the bug. Conversely, unchanged behavior on unaffected inputs can be useful regression evidence when those inputs are genuinely outside the requested behavioral change.

Place scratch validation artifacts so they are not accidentally shipped or auto-discovered by an unrelated test runner. If retaining new tests in the patch, confirm competition policy and inspect the diff. Never delete or rewrite original tests to remove failures.

## 7. Instrumentation and record layout

Proposed future experiment layout:

```text
experiments/
  configs/<immutable-config-id>.json
  splits/<dataset-version>/{train,dev,holdout}.json
  runs/<run-id>/
    experiment_manifest.json
    original_harbor_job/
    analysis/paired_outcomes.json
    analysis/failure_annotations.json
    analysis/costs.json
  releases/<release-id>/
    configuration_hashes.json
    submission_manifest.json
```

The [experiment template](templates/experiment_manifest.json) records planned versus actual execution explicitly. Include model/provider/version, prompt and code hashes, task set/digests, host details, attempt policy, costs, tool versions, network policy, split exposure, output paths and all failures. Do not log API secrets. Cost fields remain null until observed; null is not zero.

## 8. Custom Harbor integration checks

The starter supports a custom import path for an agent. Before implementing, inspect the **pinned Harbor 0.22.0** API rather than copying an adapter against a newer release. Verify constructor arguments, task setup, async execution, environment interface, time accounting, logging and completion conventions. Check whether the chosen agent is host-controlled or installed in-container before assuming endpoint visibility or runtime behavior.

Test these integration cases on external fixtures: successful edit; no edit; model error; tool timeout; agent timeout; malformed edit; large output; new file; binary file; file deletion; committed change; and interruption. The expected outcome includes preserved logs and correct collection, not necessarily a successful repair.

This is one of the places where meaningful tests are justified: a packaging or collection defect invalidates many expensive experiments. It is unnecessary to build a huge framework before a working baseline exists.

## 9. Reproducible analysis

Keep task-level data, not only an aggregate percentage. For every planned task, record attempted, setup status, agent completion, collected-patch status, official reward, duration and cost. Report the official denominator even when infrastructure fails, alongside a separately labeled diagnostic subset if useful. Never replace official scores with scores that silently omit failures.

Candidate search research needs additional fields: number generated, unique semantic/edit groups, number validated, selector, selected candidate, oracle coverage measured offline, and selection regret. Preserve the distinction between sampling budget and a single final artifact.

## 10. Build order

1. Baseline launch and complete artifact capture.
2. Frozen configuration and paired outcome analysis.
3. Failure annotation and language/tool discovery.
4. Evidence store as a small optional component.
5. Invalidation and adaptive validation ablations.
6. Optional richer retrieval/reviewer/routing.
7. Conditional candidate search and training only if rules, evidence and resources support them.

The first prototype should be small enough that each intervention can be disabled cleanly. If the system cannot reproduce its own baseline configuration, adding another research component is premature.
