# Reading log: verification, search, test generation, and ensembles

Research cutoff and reading date: **2026-10-03**. This is a targeted primary-source review, not a claim to have read every page of every appendix. “Focused full text” means the methods, relevant experiment/protocol sections, and limitations were inspected; it is stronger than an abstract-only record. Section and table locators identify the checked evidence. Numerical results below are authors' reported results, not replications. Different benchmarks, versions, denominators, models, and inference budgets must not be pooled into a leaderboard.

The [machine-readable catalog](../sources/verification.json) records URLs, exact versions, and local PDFs. The [download inventory](../papers/verification/download_manifest.json) records hashes. A [complete parse audit](../papers/verification/parse_validation.json) verified all 19 archived PDF versions and extracted all 422 pages; there were no truncated files or empty-text pages. Recoverable PDF parser warnings are recorded in that audit; parsing is not visual-layout certification. Older versions retained in the archive were preliminary reads; the records below identify the versions used in the synthesis. PDF extraction can scramble two-column tables; uncertain numbers were excluded. Reproduction quality uses post-fix ground truth only during an external research evaluation, never inside a challenge agent.

## V01 — Agentless

**Read:** arXiv v2, 2024-10-29; §§3.3, 4, 5.3, 7, Tables 1/4. [Paper](https://arxiv.org/abs/2407.01489v2) · [PDF](../papers/verification/agentless_2407.01489.pdf).

**Evidence:** Structured localization/repair/validation; 40 patch samples and 40 reproduction-test samples per issue. Tests are checked on the original repository. Regression filtering precedes reproduction filtering and normalized-patch voting. SWE-bench Lite: 96/300 resolved, reported mean inference cost $0.70/issue. Passing regression tests are obtained from repository execution rather than the benchmark's hidden pass-to-pass list.

**Limit:** The implementation is Python-oriented; AST normalization needs language adapters. Its ability to exclude predicted non-regression tests is inappropriate as a blanket MERA policy.

**Our decision:** Adopt disciplined evidence extraction and minimal patch formats. Conditional on organizer approval, use selection as an external baseline. Do not transplant its candidate count or test exclusion behavior.

## V02 — CodeMonkeys

**Read:** v2, 2025-02-03; main text, §§2.1–2.3, 3, Tables 1/2, state-machine details. [Paper](https://arxiv.org/abs/2501.14723v2) · [PDF](../papers/verification/codemonkeys_2501.14723v2.pdf).

**Evidence:** Ten paired test/edit trajectories, each state machine capped at eight iterations, yield 69.8% oracle coverage and 57.4% selected resolution on SWE-bench Verified. Reported total cost is $2,291.90, including an estimated local relevance-model cost. Tests shortlist candidates; a final execution-guided selector chooses among them. The heterogeneous submission ensemble is a separate experiment.

**Limit:** Generated tests can be wrong; the method does not exploit existing regression suites in its main selection method. Shared localization can correlate failures. Historical cost is not a current quote.

**Our decision:** Preserve the separation of generation, evidence, and selection. Borrow two-sided debugging for one evolving patch; multiple independent trajectories remain conditional on competition clarification.

## V03 — SWE-Search

**Read:** ICLR 2025 / v6, 2025-04-02; §§3–4, Table 1, Appendices I/J. [Paper](https://arxiv.org/abs/2410.20285v6) · [PDF](../papers/verification/swe_search_2410.20285v6.pdf).

**Evidence:** MCTS combines an action agent, contextual value feedback, and a final discriminator. SWE-bench Lite GPT-4o resolution rises from 25.7% for Moatless-Adapted to 31.0%. Search allows up to three node expansions and 100 iterations. The reported GPT-4o API costs are $40.86 versus $576.00. Compute comparisons include oracle pass@5 and do not establish a universal cost advantage.

**Limit:** Value confidence can be wrong; tree state must preserve code and execution context. Search overhead is material.

**Our decision:** Start with a cheap stagnation detector and evidence-grounded critique. Treat full MCTS, checkpoint branching, and debate over multiple solutions as research baselines conditional on organizer approval, not the default competition implementation.

## V04 — SWT-Bench

**Read:** NeurIPS 2024 / v3, 2025-02-07; §§3, 5, 6, Tables 2/3. [Paper](https://arxiv.org/abs/2406.12952v3) · [PDF](../papers/verification/swt_bench_2406.12952.pdf).

**Evidence:** The benchmark evaluates issue-derived tests on pre-fix and reference-fixed states and measures change coverage. On the paper's Lite evaluation, SWE-Agent+ has 19.2% fail-to-pass and 18.5% successful-test rate; these are distinct metrics. Tests can reject bad fixes, but patch acceptance precision and issue-solving recall differ.

**Limit:** Python repositories; reproducing known issues is narrower than broad regression assurance. A test that merely fails before repair is not validated as a correct oracle. Coverage of a reference patch is an offline metric unavailable during deployment.

**Our decision:** Track reproduction validity separately from tests written, coverage, and resolution. Use this task formulation in external validation; never expose challenge reference patches to obtain these metrics.

## V05 — AEGIS

**Read:** v1, 2024-11-27; §§3, 4.1–4.3, 5.3; Tables 1–3. [Paper](https://arxiv.org/abs/2411.18015v1) · [PDF](../papers/verification/aegis_2411.18015v1.pdf).

**Evidence:** Structured issue/context extraction and finite-state script construction separate generation, execution, self-review, and external review. In the paper's SWE-bench Lite setup, downstream Agentless fixes rise from 82/300 to 92/300 when using AEGIS scripts. The reproducer permits up to five restarts and five edits per restart.

**Limit:** Script mode and unit-test integration are different protocols. The headline relative-improvement language should not be mixed with later leaderboard results. Extra restarts are not automatically legal challenge attempts.

**Our decision:** Use explicit failure categories and a bounded script-repair loop within the same trajectory. Verify that failure is caused by the reported behavior, not an import error or an unconditional assertion.

## V06 — S*

**Read:** v1, 2025-02-20; §3 / Algorithm 1, §4, §7. [Paper](https://arxiv.org/abs/2502.14382v1) · [PDF](../papers/verification/s_star_2502.14382.pdf).

**Evidence:** Parallel candidates receive sequential public-test feedback; selection clusters execution behavior and generates inputs that discriminate between candidates. Experiments cover LiveCodeBench v2 and CodeContests, not repository repair. Main comparison uses 16 parallel samples and two debugging rounds. Experiments were run once.

**Limit:** Public input/output examples and self-contained programs simplify execution relative to MERA. The paper optimizes accuracy rather than minimum cost. Table 1 and conclusion differ in one headline percentage, so that number is not used here.

**Our decision:** Transfer the idea of an informative diagnostic input to one evolving repository patch. Pairwise candidate tournaments are conditional on organizer approval and require bounded execution costs and a defensible expected output.

## V07 — Large Language Monkeys

**Read:** v3, 2024-12-30; SWE-bench experiments, Table 1, §§3 and 5. [Paper](https://arxiv.org/abs/2407.21787v3) · [PDF](../papers/verification/language_monkeys_2407.21787.pdf).

**Evidence:** Repeated sampling increases oracle coverage. For DeepSeek-Coder-V2-Instruct on SWE-bench Lite, the reported coverage rises from 15.9% at one sample to 56% at 250 samples. This requires identifying which candidate is correct; it is not a deployable selected-patch result.

**Limit:** Ordinary voting/reward-based selection can saturate. Candidate independence and uniform difficulty are poor assumptions in repository tasks. Large sample counts can hide both selection problems and resource cost.

**Our decision:** Measure candidate diversity and selection loss separately in external research. Do not justify spending or challenge design using an oracle coverage headline. Repeated independent attempts are conditional on competition clarification.

## V08 — Agentic Rubrics

**Read:** v1, 2026-01-07; §§3.1–3.3 and context ablations; Figure 2. [Paper](https://arxiv.org/abs/2601.04171v1) · [PDF](../papers/verification/agentic_rubrics_2601.04171v1.pdf).

**Evidence:** A repository-browsing expert writes weighted, concrete criteria; a judge scores patches without executing tests. Best@16 on SWE-bench Verified is 54.2% for Qwen3-Coder-30B-A3B and 40.6% for Qwen3-32B. Claude Sonnet 4.5 generates verifier artifacts; GPT-5 with low reasoning judges them. Candidate generators, expert, and judge are different models.

**Limit:** These are multi-rollout selected results. “Execution-free scoring” does not mean free context collection, no tools, or no frontier-model expense. Rubrics may encode mistaken assumptions.

**Our decision:** Try a compact repository-grounded contract check on the current patch, recording evidence and uncertainty. Selection across multiple patches remains conditional. Compare against spending the same budget on a stronger single solver.

## V09 — Rethinking agent-generated tests

**Read:** v2, 2026-04-09; §§2, 5, 6, Tables 7/8. [Paper](https://arxiv.org/abs/2602.07900v2) · [PDF](../papers/verification/rethinking_tests_2602.07900v2.pdf).

**Evidence:** A mini-SWE-agent study distinguishes six models' testing behavior, then intervenes on four. On 500 Verified tasks, encouraging GPT-5.2 tests leaves resolution at 359 while increasing mean output tokens 19.8%. Discouraging Kimi K2 Thinking tests changes 317 resolved to 304 and reduces input tokens 49.0%. Outcome changes do not reach the reported significance threshold; efficiency effects can be large.

**Limit:** Failure to detect significance is not proof of equivalence. Detection relies on test-like filenames and AST rules; diagnostic scripts can be missed. One scaffold and Python benchmark limit transfer.

**Our decision:** Optimize useful information, not test counts. A causal comparison of assertion quality, diagnostic probes, and mandatory test writing is a stronger research proposal than simply adding another tester agent.

## V10 — DiffCodeGen

**Read:** v1, 2026-05-19; §§3–4, Algorithm 1. [Paper](https://arxiv.org/abs/2605.20473v1) · [PDF](../papers/verification/diffcodegen_2605.20473v1.pdf).

**Evidence:** Diverse standalone code samples are executed on fuzzed inputs and clustered by behavior; selection takes a medoid from the largest cluster. Selection itself does not need an LLM judge. Library mode can still call an LLM to construct a fuzz driver. Coverage collection is anchored in a selected reference candidate, which is not ground truth.

**Limit:** Evidence comes from code-generation tasks, not a MERA repair evaluation. Wrong-majority agreement, invalid input distributions, missing stateful fixtures, and reference-candidate coverage bias remain concerns.

**Our decision:** Use only focused, contract-valid property/fuzz probes in a competition prototype. Whole-candidate behavioral clustering is an exploratory external baseline and is conditional on organizer approval for challenge use.

## V11 — RISA

**Read:** v1, 2026-08-23; §§3–4, Appendices F–H, Tables 5/6. [Paper](https://arxiv.org/abs/2608.22191v1) · [PDF](../papers/verification/risa_2608.22191v1.pdf).

**Evidence:** MoE routing fingerprints guide action diversity and terminal patch agreement. Default configuration: four attempts, 16 sibling actions per step, 50 steps. Across the gpt-oss conditions, terminal routing arbitration improves the reported macro-average from 44.9% uniform choice to 48.2%. An appendix tests a cheaper uncontrolled sampling pool.

**Limit:** Requires router access unavailable from ordinary closed APIs. Its timeout-patch regrading convention materially changes scores; exact denominators and eligibility filters matter. Expensive steering does not show uniformly decisive end-to-end gains.

**Our decision:** Low priority for the competition. Investigate only if a self-hosted sparse model is already competitive and organizer-approved internal sampling exists; compare cheap text consensus and uncontrolled generation first.

## V12 — SWE-rebench V2

**Read:** v2, 2026-06-01; collection, validation, installation, quality sections. [Paper](https://arxiv.org/abs/2602.23866v2) · [PDF](../papers/verification/swe_rebench_v2_2602.23866v2.pdf).

**Evidence:** Language-agnostic task collection uses setup agents and quality assessment. The retained dataset contains 32,079 stable tasks from 3,617 repositories across 20 languages, alongside a larger instruction/metadata collection. Stored environment images total 26.36 TiB.

**Limit:** Automated quality filtering is fallible. Language coverage does not guarantee sufficient high-quality examples in each target ecosystem. Installation success, ambiguity, restrictive tests, and temporal contamination are separate dimensions.

**Our decision:** Select a small project-disjoint multilingual development set and precheck environment reliability. Do not download the entire image collection. Preserve future-language holdouts and keep challenge solutions/evaluation artifacts out of development data.

## V13 — Otter

**Read:** ICML 2025 / v2, 2025-05-30; §§4–7, Tables 1–4, Figure 6. [Paper](https://arxiv.org/abs/2502.05368v2) · [PDF](../papers/verification/otter_2502.05368.pdf).

**Evidence:** Localization, self-reflective planning, and rule-based repairs produce issue-derived tests. GPT-4o Otter++ obtains 166/449 fail-to-pass tests on TDD-Bench-Verified. Paper-reported API cost is $0.09/instance for Otter++, excluding infrastructure. One illustrated patch filter raises precision from 60.8% to 91.9% while recall falls to 33%.

**Limit:** Better acceptance precision can discard correct fixes. One test file/block and Python-only evaluation restrict transfer. Cost figures quoted by later papers may use different configurations; use the original paper's scope.

**Our decision:** Generated tests should carry reliability estimates. Do not make every failing generated test a hard rejection, and do not conflate acceptance precision with the probability of solving a task.

## V14 — e-Otter++

**Read:** ICSE 2026 / v3, 2026-01-22; §§3–4, Tables 2/3/8. [Paper](https://arxiv.org/abs/2508.06365v3) · [PDF](../papers/verification/e_otter_2508.06365v3.pdf).

**Evidence:** A critic inspects whether a test fails for the issue's reason, requests useful context, and drives repair. Heterogeneous issue/context prompts produce ten tests; code-assisted selection uses five normalized candidate patches. Claude 3.7 Sonnet obtains 283/449 on TDD-Bench-Verified and 145/276 on SWT-bench Lite.

**Limit:** Code-assisted test selection can couple test and repair errors. Test counts and denominators differ from later reproduction work. Unit-test mode is not AEGIS script mode.

**Our decision:** Adopt issue-linked failure diagnosis; postpone the candidate matrix pending organizer clarification. Never run a challenge gold patch to validate a generated oracle. The archived download was originally unversioned; its printed v3 marker was checked and the filename corrected.

## V15 — ReProAgent

**Read:** v1, 2026-07-10; §§3–6, Tables 4–11. [Paper](https://arxiv.org/abs/2607.09123v1) · [PDF](../papers/verification/reproagent_2607.09123v1.pdf).

**Evidence:** Localization, execution-path analysis, assertion planning, and reviewed generation yield 156/267 and 303/431 fail-to-pass reproductions on its Lite/Verified subsets. Mean reported GPT-5-mini cost is $0.14/instance. Downstream Qwen3-Coder SWE-agent resolution rises from 317/500 to 327/500; Agentless from 188/500 to 201/500.

**Limit:** Python-only evidence; selected reproduction denominators differ from earlier studies. A localization table has a one-instance denominator discrepancy relative to the headline, so that analysis should not be treated as exact without clarification. Model and cost comparisons across papers are not controlled.

**Our decision:** Reproduce a lightweight semantic review without committing to a graph database. Measure whether each stage improves resolution under matched budgets and transfers to Go/PHP and unseen languages.

## V16 — SWE-RL / Agentless Mini

**Read:** NeurIPS 2025 / v2, 2025-12-01; §§2.1 and 3.1, Agentless Mini discussion. [Paper](https://arxiv.org/abs/2502.18449v2) · [PDF](../papers/verification/swe_rl_2502.18449.pdf).

**Evidence:** Offline reinforcement learning uses edit similarity to reference patches. Llama3-SWE-RL-70B's 41.0% SWE-bench Verified result uses Agentless Mini, **500 generated patches and the top 30 reproduction tests per issue**, then submits one selected patch. Training uses 512 H100 GPUs for about 32 hours.

**Limit:** This is not single-sample performance and not a cheap task-level RL recipe. Reference-patch similarity is a training signal on permitted data, not a deployable verifier. Alternative valid implementations may receive different similarity rewards.

**Our decision:** Treat the checkpoint/scaffold as historical evidence for test-based scaling, not a near-term training plan. No challenge reference patch can enter training, selection, or agent context.

## V17 — SWE-Bench Pro V2 protocol

**Read:** official 2026-09-22 release page, accessed 2026-10-03. [Source](https://labs.scale.com/leaderboard/swe_bench_pro_public_v2).

**Evidence:** The release describes 642 public tasks after dropping 89 invalid cases from 731; 69 instruction corrections; a two-sided reference/empty-patch gate; restricted agent networking; and regrading agent diffs in pristine images. It documents cases where environment mutation or access to code hosts affected interpretation.

**Limit:** This is another benchmark's protocol, not a MERA rule or a reason to alter Harbor. A dynamic leaderboard should not be treated as a frozen experiment.

**Our decision:** On external development data, replay the exported patch in a clean environment to distinguish real code fixes from transient environment state. Keep competition grading exactly as supplied and retain full evidence trails.

## Follow-up reading, not claimed as completed

Mutation testing and metamorphic testing literature deserve a separate systematic review before claiming methodological novelty. AssertFlip, Issue2Test, CoverUp, process-reward methods, and adaptive stopping policies are useful citation-chasing leads encountered in the papers above. They are not counted as read studies here. Likewise, a complete 2026 survey would require further forward/backward citation search and current artifact replication.
