# Challenge facts, uncertainties, and competitive target

Research snapshot: **3 October 2026**. Source precedence for execution is the organizer's current competition rules and the exact released task package. A paper about SWE-MERA is background, not the specification of this competition. This dossier is research and planning; no model benchmark or competition submission was performed.

## 1. What we are trying to win

The [official competition page](https://ods.ai/competitions/swe-mera-challenge) describes three stages:

| Stage | Published dates | Languages | Development implications |
|---|---|---|---|
| I, public | 13 July–12 October 2026 | Go, Python, PHP | Public debugging is broadly permitted; each submitted run still has one attempt per task. |
| II, private | 12 October–15 November 2026 | Public languages plus undisclosed Language 1 | Hidden data; at most three scoring submissions daily. Prioritize transfer. |
| III, private | 16–18 November 2026 | Adds undisclosed Language 2 | Very short adaptation window. Freeze a robust fallback before this stage. |
| Final | November 2026 | Final private evaluation | Exact weighting and tie-breaking need clarification. |

The page header gives July 12 as the overall opening date, whereas its timeline gives July 13 for Stage I. The October 12 boundary is also shared. Confirm cutoff times/timezone; these differences do not justify inventing a precise deadline. The page describes allow-listed networking and organizer GPU access for self-hosted models, but does not specify a GPU allocation. These are planning inputs, not reserved resources.

**Strategic inference:** optimizing only the current 49 tasks is insufficient. A winning system must retain useful behavior on new repositories and at least two previously undisclosed languages. We should optimize a general repair policy and portable tooling, then use public feedback to diagnose classes of failure.

## 2. Current public target

The [official leaderboard](https://ods.ai/competitions/swe-mera-challenge/leaderboard), viewed on this research date, displayed **0.8163** as the highest public pass@1. On a 49-task denominator this is consistent with **40/49** after rounding; **41/49 = 83.67%** would exceed that snapshot. This is not a forecast of the final winning score. No system description was available in the visible table, so we cannot infer its model, cost, search policy, or hidden-stage strength.

One extra solved public task changes the score by **2.0408 percentage points**. Therefore a one-task gain may be practically valuable in the competition while providing weak evidence for a general scientific claim. Publication evaluation needs more data and paired comparisons.

## 3. Starter audit

Authoritative local source: [starter README](../../upstream/SWE-MERA-CHALLENGE/README.md), [manifest](../../upstream/SWE-MERA-CHALLENGE/dataset.toml), and public `task.toml` metadata at commit `a66dec902ecf72d614bd96a3fa0d4ded857ffef7`. The checkout remained clean during this research. Machine-readable extraction: [task_metadata.json](sources/task_metadata.json).

| Property | Verified value | Consequence |
|---|---|---|
| Public tasks | 49 | Small, high-variance development set |
| Languages | Go 18, Python 16, PHP 15 | Language-aware diagnostics; pooled score alone can hide weakness |
| Difficulty | Easy 10, medium 23, hard 16 | Difficulty labels are descriptive, not validated probability estimates |
| Agent time | 3,600 s/task | Include all model/tool latency in the usable budget |
| Verifier time | 3,600 s/task | Distinct from the agent phase |
| Task resources | 2 CPU, 4,096 MB RAM, 16,384 MB storage, no task GPU | Avoid unbounded local search, indexes, or concurrent full suites |
| Runtime | Harbor 0.22.0; Python 3.12 in starter instructions | Pin execution rather than silently upgrading |
| Container platform | linux/amd64 | Apple Silicon emulation can change timeout behavior |
| Submission origin | Harness-collected `/testbed` diff and original job artifacts | A good patch without the right job provenance is insufficient |

The metadata yields this difficulty distribution:

| Language | Easy | Medium | Hard |
|---|---:|---:|---:|
| Go | 0 | 12 | 6 |
| Python | 7 | 4 | 5 |
| PHP | 3 | 7 | 5 |

The Go metadata includes repository/base-commit fields; the other 31 task metadata files do not. The inventory records `unknown` for missing repository fields instead of deriving repository identities from solutions or evaluation artifacts. This audit did not inspect task issue bodies, gold patches, example solution diffs, or evaluation test files.

All 49 inspected task definitions use the same agent allow-list: `openrouter.ai`, `host.docker.internal`, and three Docker registry/CDN hosts. This is narrower than the competition page's general discussion of package repositories. **Implementation consequence:** an agent/provider advertised in a README example is not proof that its direct network endpoint works from this pinned task environment. Validate the actual permitted route; do not bypass the policy. Organizer-approved changes may be needed for tools or model hosts.

## 4. Exact optimization objective

For task i, define binary reward `r_i = 1` only if the official verifier resolves the issue and preserves required behavior; otherwise `r_i = 0`. Public score is `sum(r_i)/49`. The starter specifies that all `fail_to_pass` tests must pass and all `pass_to_pass` tests remain passing. Partial fixes receive no partial credit. Test counts are not weights: one very large suite still contributes one task reward.

The operational objective is to maximize expected resolved tasks subject to attempt, runtime, resource, cost, network, and provenance constraints. A useful *diagnostic decomposition*, not an independence assumption, is:

`P(score=1) = P(valid execution) × P(valid deliverable | execution) × P(evaluator acceptance | execution, deliverable)`.

This is a chain-rule decomposition with valid execution/deliverable defined as necessary for a counted acceptance. Evaluator acceptance is not automatically semantic correctness; the latter needs a separately defined audit.

This explains why fixing environment failures and patch collection can outperform another layer of reasoning. Record all three stages rather than attributing every zero to model intelligence.

## 5. What one attempt does and does not establish

| Action | Treatment in our plan | Reason |
|---|---|---|
| Read issue and pre-fix repository, search code, run available tests, edit and re-test in one continuous trial | Conservative core workflow | Normal agent development; one final harness-collected patch |
| Submit a new public run with a revised general system | Public-development option | Public debugging is permitted; keep one attempt per task within each run |
| Read gold patches, injected evaluation tests, or use task-specific external fix commits | Exclude | Directly conflicts with rules |
| Edit official results or cherry-pick task patches across Harbor jobs | Exclude | Breaks run provenance and stated packaging expectations |
| Disable/delete/rewrite original repository tests | Exclude | Explicit starter prohibition |
| Multiple independent candidate patches in one trial; MCTS; test/edit populations | Conditional experiment | One final patch alone does not establish that internal best-of-N is allowed |
| Choose one model at task start using a frozen routing rule | Public-development option | Stage I permits model/harness choice; private execution arrangements still need confirmation |
| Multiple independent solvers/candidates in one trial | Clarify attempt accounting | Internal branching is different from ordinary tool use or choosing a model before solving |
| Read-only reviewer in the same ongoing trial | Architecture option; document cost and role | A reviewer need not use a different model or launch an independent solve |
| Re-run a task after infrastructure failure | Follow organizer policy | Do not silently convert retries into extra attempts |
| Learn across private tasks or from private feedback | Clarify; default to frozen policy and isolated task state | Risks hidden-set adaptation and provenance ambiguity |

**Do not conflate** a daily submission quota, per-run attempts, independent samples, sequential edits, selected-best performance, and oracle pass@k. They describe different resources and information access. For research we can study candidate search on separate, disjoint tasks, report it accurately, and retain a competition mode with one evolving trajectory.

## 6. Infrastructure priorities

1. Start with the previously agreed Luna experiment only after verifying its actual integration. A desktop subagent identifier is not automatically a LiteLLM provider model name. The workspace records `gpt-5.6-luna` as the earlier experimental preference, not a verified Harbor endpoint or a winning model selection.
2. Smoke-test the runner and collection path with organizer-supported procedures. The oracle exists for harness validation; its patch must never enter the solver context or training data. Record infrastructure health separately from model performance.
3. Use the Mac for development and small checks. Prefer a native x86_64 scoring environment if public sweeps show emulation-induced instability. No rental has been made or priced in this dossier.
4. Cache images and dependencies where permitted, pin versions, and budget RAM per concurrent task. Concurrency is a throughput setting, not a way to increase task CPU limits.
5. Preflight the actual model endpoint, tool schema, output limits, timeouts, and rate limits before a sweep. Handle transient provider errors without turning them into hidden independent solve attempts.
6. Keep the final code inside `/testbed`. Ensure logs, scratch tests, generated data and dependencies do not pollute the patch. Check the actual collection exclusions rather than assuming all temporary files are omitted.

## 7. Submission facts and ambiguities

The competition page expects the contents of one timestamped Harbor job directory, with metadata at ZIP root and one trial directory per task. The local packaging script is an archiver, not a semantic validator. The root workspace already notes that the script's default filename is `submission.zip`, whereas prose uses `sample_submission.zip`; use an explicit output path and validate the archive structure. Do not use the example CSV/diff folder as a substitute for the current documented job-directory format.

The README's wording about penalizing submissions that match gold patches can be read too broadly: an independently produced short correct edit may naturally coincide with a maintainer edit. Ask the organizers how independent provenance is assessed. Do not cosmetically rewrite a correct patch to evade a similarity check; preserve its actual trajectory.

## 8. Organizer questions to resolve, prepared but not sent

These questions identify facts that would change the system design. Research and development can continue meanwhile.

1. Does one attempt allow multiple internal candidate branches, MCTS, independent model calls, or a committee selecting a single final patch within one Harbor trial and timeout? Please distinguish sequential repair iteration from independent restarts.
2. Are multiple models and remote specialized verifiers allowed within one trial, and do all costs/latencies need reporting?
3. What information is returned after private scoring? May systems use private-task-specific memory between submissions? Is the final evaluation on another unseen set?
4. What are the Stage II/III submission format, model/harness execution arrangements, network policy, GPU allocation, and any additional per-team budgets?
5. What are the final task/language weights, tie-breaker, eligible submissions, and freeze deadline/timezone?
6. How are provider outages, image pull failures and verifier failures handled without violating attempt limits?
7. Are independently generated new tests permitted in the submitted diff? May scratch tests be kept outside auto-discovery paths during development?
8. How are independently produced patches that naturally match a small maintainer fix evaluated?
9. Is there a challenge report, proceedings, workshop or invited-paper route associated with ICSE 2027? What is its actual CFP?

## 9. Publication timing

The [ICSE 2027 main Research Track CFP](https://conf.researchr.org/track/icse-2027/icse-2027-research-track) gives June 23, 2026 for abstracts and June 30, 2026 for papers. Those dates precede this research date. Starting this work now does not create an opportunity to submit a new main-track paper to that deadline. A challenge paper, relevant workshop, later conference, journal, or preprint may be suitable, but no unverified venue deadline or acceptance promise is assumed.

Our research contribution should be valid independently of a competition rank: an explicit method, meaningful controls, fresh multilingual evaluation, and reproducible traces. See [publication design](05_evaluation_and_publication.md) and [research prospects](08_research_prospects.md).
