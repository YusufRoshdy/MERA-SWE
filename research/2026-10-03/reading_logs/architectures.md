# Reading log: agent architectures and localization

Read on **2026-10-03**. Records distinguish full-text sections actually inspected from abstract-only triage. No record claims an exhaustive line-by-line reading. Scores are author-reported, not reproduced. Implementation and transfer paragraphs are our proposed analysis. All publication dates precede the research cutoff; no future-dated paper is used.

Some full-text versions inspected differ from the latest version: this is recorded explicitly. Downloading a PDF does not upgrade its reading-depth label. All 18 archived papers additionally passed strict pypdf parsing, page enumeration, and text extraction on every page; this is an integrity check, not additional reading depth. Structured `date` fields refer to first arXiv submission dates, not the dates of the inspected revisions. See `../sources/architectures.json` for structured metadata and archive status.

## 1. SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering

**ID:** `arch-swe-agent` · **Year:** 2024 · **Reading depth:** full_text_sections: introduction, interface design, experimental setup, results and ablations.

**Source:** [SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering](https://arxiv.org/abs/2405.15793) · [PDF, inspected version](https://arxiv.org/pdf/2405.15793v3)

**Method.** A tailored interface packages repository search, bounded viewing, edits, and concise execution feedback.

**Evidence and protocol.** GPT-4 Turbo resolves 12.47% of full SWE-bench and 18% of Lite; the paper compares interface variants on Lite.

**Limitations.** Model era and Python-heavy repository benchmark limit transfer. Historical costs are not current prices.

**MERA transfer—our analysis.** Adopt reliable edits and concise observations as hypotheses; do not assume specialized tools beat a modern shell-trained backbone.

**Implementation / ablation—our proposal.** Match model and budget; compare shell-only, bounded structured tools, and syntax-check feedback. Log failed edits and navigation overhead.

**Implementation status.** MIT (repository documentation, 2026-10-03).

## 2. mini-SWE-agent repository and architecture documentation

**ID:** `arch-mini-swe-agent` · **Year:** continuously updated software · **Reading depth:** repository_readme: architecture, intended use, integration examples, license label.

**Source:** [mini-SWE-agent repository and architecture documentation](https://github.com/SWE-agent/mini-swe-agent)

**Method.** Minimal bash-based agent using independent command execution and linear message history.

**Evidence and protocol.** Software documentation, not a controlled paper experiment; current README performance claims are not used as a comparable score.

**Limitations.** Default implementation and benchmark configurations evolve. Simple control flow does not guarantee successful environment integration.

**MERA transfer—our analysis.** Natural baseline for Go/Python/PHP and unknown languages because its action interface does not require a language parser.

**Implementation / ablation—our proposal.** Pin revision and Harbor integration; add instrumentation before adding capabilities. Compare every extension with this baseline.

**Implementation status.** MIT (repository license label, 2026-10-03).

## 3. Agentless: Demystifying LLM-based Software Engineering Agents

**ID:** `arch-agentless` · **Year:** 2024 · **Reading depth:** full_text_sections: localization, repair, validation, setup and selected ablations.

**Source:** [Agentless: Demystifying LLM-based Software Engineering Agents](https://arxiv.org/abs/2407.01489) · [PDF, inspected version](https://arxiv.org/pdf/2407.01489v2)

**Method.** Fixed stages localize hierarchically, sample edits, and select a patch with generated reproduction and regression evidence.

**Evidence and protocol.** The v2 paper reports 32% on 300 SWE-bench Lite tasks with internal patch sampling/selection.

**Limitations.** A final submitted patch is distinct from one model completion. Restricted search can discard the true location early.

**MERA transfer—our analysis.** Use as an interpretable workflow comparator and as a source of modular localization/validation designs.

**Implementation / ablation—our proposal.** Compare staged versus interactive control with identical model and resource budget; allow a documented re-localization transition.

**Implementation status.** MIT (GitHub license API, 2026-10-03).

## 4. OpenHands: An Open Platform for AI Software Developers as Generalist Agents

**ID:** `arch-openhands` · **Year:** 2024 · **Reading depth:** full_text_sections: platform overview, actions/event state, agent hub; latest abstract/version history checked.

**Source:** [OpenHands: An Open Platform for AI Software Developers as Generalist Agents](https://arxiv.org/abs/2407.16741) · [PDF, inspected version](https://arxiv.org/pdf/2407.16741v2)

**Method.** A general platform connects agents, sandboxed code execution, event state, and delegation.

**Evidence and protocol.** Paper evaluation spans 15 benchmark tasks; the inspected v2 predates the current software and the latest v3 paper.

**Limitations.** A platform name does not identify a model, agent, runtime, prompt, or compute budget.

**MERA transfer—our analysis.** Viable Harbor alternative and SDK substrate when structured tools or specialist integration are needed.

**Implementation / ablation—our proposal.** Pin agent/runtime versions; compare the same backbone and task set against mini-SWE-agent with equivalent time budgets.

**Implementation status.** MIT (repository license API, 2026-10-03).

**Version caution.** v3, 2025-04-18; architecture sections read from v2.

## 5. Executable Code Actions Elicit Better LLM Agents

**ID:** `arch-codeact` · **Year:** 2024 · **Reading depth:** abstract_and_metadata.

**Source:** [Executable Code Actions Elicit Better LLM Agents](https://arxiv.org/abs/2402.01030) · [PDF, inspected version](https://arxiv.org/pdf/2402.01030v4)

**Method.** Executable Python provides a compositional action space with execution feedback.

**Evidence and protocol.** Original study examines 17 LLMs on API-Bank and a newly curated benchmark; abstract reports gains over alternative action formats.

**Limitations.** Not a direct multilingual repository-repair comparison. Full experimental tables were not read in this pass.

**MERA transfer—our analysis.** Supports considering expressive execution tools, but language of action is separate from language of repository.

**Implementation / ablation—our proposal.** Compare a shell interface with structured tools before introducing an additional Python interpreter state.

## 6. Aider repository-map and supported-language documentation

**ID:** `arch-aider` · **Year:** continuously updated software · **Reading depth:** official_documentation: repository map, language support table; repository license metadata.

**Source:** [Aider repository-map and supported-language documentation](https://aider.chat/docs/repomap.html)

**Method.** Ranks repository symbols/dependencies into a token-budgeted map; language support includes Go, PHP, and Python.

**Evidence and protocol.** Implementation documentation rather than causal evaluation of repository-issue repair success.

**Limitations.** A syntax-supported language may still have unresolved semantic references. Pair-programming benchmarks are not MERA.

**MERA transfer—our analysis.** Useful multilingual map implementation reference and compact-context baseline.

**Implementation / ablation—our proposal.** Provide the same token budget with random, lexical, and graph-ranked symbols; measure cold-start overhead and repair outcomes.

**Implementation status.** Apache-2.0 (GitHub license API, 2026-10-03).

## 7. AutoCodeRover: Autonomous Program Improvement

**ID:** `arch-autocoderover` · **Year:** 2024 · **Reading depth:** full_text_sections: search approach and evaluation, especially sections 6.1 and 6.2.

**Source:** [AutoCodeRover: Autonomous Program Improvement](https://arxiv.org/abs/2404.05427) · [PDF, inspected version](https://arxiv.org/pdf/2404.05427v3)

**Method.** Program-structure search builds repair context; an additional experiment supplies spectrum-based localization.

**Evidence and protocol.** Lite: standard pass@1 19%, pass@3 26%; SBFL variant 22% with developer-written task tests available.

**Limitations.** The SBFL variant has privileged test access relative to MERA. Current main license is source-available, not permissive.

**MERA transfer—our analysis.** Use source-structured retrieval and only legal, agent-generated reproductions. Keep these distinct from the original SBFL protocol.

**Implementation / ablation—our proposal.** Compare lexical plus AST retrieval against lexical-only; conditional coverage only after a valid public reproduction.

**Implementation status.** SONAR Source-Available License v1.0 (raw LICENSE read, 2026-10-03).

## 8. CodeR: Issue Resolving with Multi-Agent and Task Graphs

**ID:** `arch-coder` · **Year:** 2024 · **Reading depth:** full_text_sections: task graph, fault localization, roles, experimental setup.

**Source:** [CodeR: Issue Resolving with Multi-Agent and Task Graphs](https://arxiv.org/abs/2406.01304) · [PDF, inspected version](https://arxiv.org/pdf/2406.01304v1)

**Method.** Predefined task graphs coordinate manager, reproducer, localizer, editor, and verifier; localization combines textual and execution evidence.

**Evidence and protocol.** Reports 28.33% resolved on SWE-bench Lite, submitting once per issue.

**Limitations.** Internal interaction and tests differ from one-shot generation; dynamic localization depends on reproduction and usable coverage.

**MERA transfer—our analysis.** Treat roles as bounded capabilities and retain a single writer; avoid copying Python-specific assumptions.

**Implementation / ablation—our proposal.** Single solver versus graph-controlled roles at equal total budget; ablate graph control separately from specialist prompts.

## 9. MAGIS: LLM-Based Multi-Agent Framework for GitHub Issue Resolution

**ID:** `arch-magis` · **Year:** 2024 · **Reading depth:** full_text_sections: empirical motivation, method, roles, setup and result table.

**Source:** [MAGIS: LLM-Based Multi-Agent Framework for GitHub Issue Resolution](https://arxiv.org/abs/2403.17927) · [PDF, inspected version](https://arxiv.org/pdf/2403.17927v2)

**Method.** Manager, repository custodian, developers, and QA cooperate on planning and edits.

**Evidence and protocol.** 13.94% resolved on a 25% SWE-bench subset; section 4.1 states files requiring modification were provided.

**Limitations.** This is not an end-to-end localization score. Repository evolution memory also assumes information unavailable in a one-snapshot task.

**MERA transfer—our analysis.** Review/decomposition ideas may transfer, but supplied gold locations and cross-task solution memory must not.

**Implementation / ablation—our proposal.** Compare source-grounded independent reviewer with same-budget self-review; measure harmful revision as well as rescued patches.

## 10. RepoGraph: Enhancing AI Software Engineering with Repository-level Code Graph

**ID:** `arch-repograph` · **Year:** 2024 · **Reading depth:** abstract_and_full_text_scan: overview; detailed tables not audited.

**Source:** [RepoGraph: Enhancing AI Software Engineering with Repository-level Code Graph](https://arxiv.org/abs/2410.14684) · [PDF, inspected version](https://arxiv.org/pdf/2410.14684v2)

**Method.** A repository graph acts as a plug-in context/navigation module for existing repair systems.

**Evidence and protocol.** Paper reports improvements in four methods on SWE-bench and evaluates CrossCodeEval; no aggregate score reused here.

**Limitations.** Completion and repair are different tasks; graph benefit can be confounded by additional context.

**MERA transfer—our analysis.** Modular graph providers are preferable to hardwiring the repairer to one representation.

**Implementation / ablation—our proposal.** Same retrieved snippets with edges removed, shuffled, or accurately supplied; account for indexing and refresh costs.

## 11. LocAgent: Graph-Guided LLM Agents for Code Localization

**ID:** `arch-locagent` · **Year:** 2025 · **Reading depth:** full_text_sections: representation overview, tool design, selected localization results and ablations.

**Source:** [LocAgent: Graph-Guided LLM Agents for Code Localization](https://arxiv.org/abs/2503.09089) · [PDF, inspected version](https://arxiv.org/pdf/2503.09089v2)

**Method.** Typed code graph plus entity search, retrieval, and multi-hop traversal guides localization.

**Evidence and protocol.** Evaluates top-k file/module/function localization on SWE-bench Lite and Loc-Bench; downstream headline includes pass@10.

**Limitations.** Published graph and training setting are Python-centered; top-k overlap and pass@10 are not MERA pass@1.

**MERA transfer—our analysis.** Most useful as a graph-tool design prior; require Go/PHP adapters and an unknown-language fallback.

**Implementation / ablation—our proposal.** Ablate edge types, traversal, and sparse search under a matched context budget; measure final selected-patch success.

**Implementation status.** Apache-2.0 (GitHub license API, 2026-10-03).

## 12. OrcaLoca: An LLM Agent Framework for Software Issue Localization

**ID:** `arch-orcaloca` · **Year:** 2025 · **Reading depth:** abstract_and_full_text_scan: overview; latest v2 metadata checked.

**Source:** [OrcaLoca: An LLM Agent Framework for Software Issue Localization](https://arxiv.org/abs/2502.00350) · [PDF, inspected version](https://arxiv.org/pdf/2502.00350v1)

**Method.** Priority scheduling, action decomposition, relevance scoring, and distance-aware pruning organize code exploration.

**Evidence and protocol.** Abstract reports 65.33% function match on Lite and +6.33 percentage points in a downstream repair integration.

**Limitations.** Function-match definitions and the downstream baseline matter; full result table/model details were not audited here.

**MERA transfer—our analysis.** Scheduling can be adapted independently of the original language-specific parser.

**Implementation / ablation—our proposal.** Keep graph and model fixed; compare FIFO, relevance-priority, and novelty-aware exploration.

**Version caution.** v2, 2025-10-10; ICML 2025 metadata.

## 13. CoSIL: Software Issue Localization via LLM-Driven Code Repository Graph Searching

**ID:** `arch-cosil` · **Year:** 2025 · **Reading depth:** full_text_sections: problem definition, graph construction, search and pruning methods.

**Source:** [CoSIL: Software Issue Localization via LLM-Driven Code Repository Graph Searching](https://arxiv.org/abs/2503.22424) · [PDF, inspected version](https://arxiv.org/pdf/2503.22424v1)

**Method.** On-demand module/function exploration narrows candidates and prunes irrelevant context.

**Evidence and protocol.** Qwen2.5-Coder-32B abstract reports 43% and 44.6% top-1 localization on Lite and Verified respectively.

**Limitations.** The method defines Python modules and language-specific search functions; no pre-indexing does not mean no parser dependence.

**MERA transfer—our analysis.** Use incremental structure where full indexing is expensive; retain source evidence for model-inferred relations.

**Implementation / ablation—our proposal.** Compare prebuilt versus on-demand graph under cold-start timing; separately ablate pruning and iterative exploration.

## 14. Extracting Conceptual Knowledge to Locate Software Issues

**ID:** `arch-repolens` · **Year:** 2025 · **Reading depth:** abstract_and_introduction; latest v2 abstract and metadata checked.

**Source:** [Extracting Conceptual Knowledge to Locate Software Issues](https://arxiv.org/abs/2509.21427) · [PDF, inspected version](https://arxiv.org/pdf/2509.21427v1)

**Method.** RepoLens groups scattered functionalities into issue-relevant conceptual concerns.

**Evidence and protocol.** Evaluates localization on SWE-Lancer-Loc, 216 tasks; reports gains across Agentless, OpenHands, and mini-SWE-agent.

**Limitations.** Localization-only evidence and offline knowledge extraction costs limit immediate repair conclusions.

**MERA transfer—our analysis.** Try issue-local concern maps with source pointers before whole-repository summarization.

**Implementation / ablation—our proposal.** Same snippets with source-linked concern grouping versus generic summaries and no grouping; measure missing-change errors.

**Version caution.** v2, 2025-10-04.

## 15. CodeScout: An Effective Recipe for Reinforcement Learning of Code Search Agents

**ID:** `arch-codescout` · **Year:** 2026 · **Reading depth:** full_text_sections: motivation, data/environment, scaffold, reward and training setup.

**Source:** [CodeScout: An Effective Recipe for Reinforcement Learning of Code Search Agents](https://arxiv.org/abs/2603.17829) · [PDF, inspected version](https://arxiv.org/pdf/2603.17829v1)

**Method.** RL trains a terminal-based localizer with structured file/module/function predictions.

**Evidence and protocol.** Evaluates localization derived from SWE-bench Lite, Verified, and Pro. Training extraction excludes non-Python files and file creation/deletion issues.

**Limitations.** A language-agnostic action interface does not establish multilingual learned behavior. Training labels derive from maintainer edits.

**MERA transfer—our analysis.** Potential cheap specialist, subject to held-out language evaluation and model/data license verification.

**Implementation / ablation—our proposal.** Base versus trained localizer with the same repair model; evaluate Go/PHP, new files, configuration changes, and unknown languages.

**Implementation status.** MIT for code (GitHub license API, 2026-10-03); weights/data separate.

## 16. SWE-Pruner: Self-Adaptive Context Pruning for Coding Agents

**ID:** `arch-swe-pruner` · **Year:** 2026 · **Reading depth:** abstract_and_metadata; implementation README excerpt.

**Source:** [SWE-Pruner: Self-Adaptive Context Pruning for Coding Agents](https://arxiv.org/abs/2601.16746) · [PDF, inspected version](https://arxiv.org/pdf/2601.16746v4)

**Method.** Goal-conditioned 0.6B neural skimmer selects relevant code lines.

**Evidence and protocol.** Abstract reports 23–54% token reduction in agent tasks across evaluated settings.

**Limitations.** Detailed per-model tradeoffs were not audited. Another inference service adds latency, deployment, and possible information loss.

**MERA transfer—our analysis.** Useful after context size becomes a measured bottleneck; preserve original outputs and reversible access.

**Implementation / ablation—our proposal.** Deterministic truncation versus learned pruning; include pruning latency, billed cost, cache effects, and solve rate.

## 17. SWE-Pruner Pro: The Coder LLM Already Knows What to Prune

**ID:** `arch-swe-pruner-pro` · **Year:** 2026 · **Reading depth:** abstract_and_metadata.

**Source:** [SWE-Pruner Pro: The Coder LLM Already Knows What to Prune](https://arxiv.org/abs/2607.18213) · [PDF, inspected version](https://arxiv.org/pdf/2607.18213v1)

**Method.** A small head uses the coder model internal representations to classify lines for retention.

**Evidence and protocol.** Abstract reports up to 39% token savings across two open-weight backbones and four multi-turn benchmarks.

**Limitations.** Requires model internals; not available as a wrapper around ordinary closed APIs. Full tables were not read.

**MERA transfer—our analysis.** A self-hosted research option, not a prerequisite for a near-term API-based attempt.

**Implementation / ablation—our proposal.** Compare identical backbones with and without pruning; include head overhead and cross-language retention failures.

## 18. SWE-AGILE: A Software Agent Framework for Efficiently Managing Dynamic Reasoning Context

**ID:** `arch-swe-agile` · **Year:** 2026 · **Reading depth:** abstract_and_repository_documentation.

**Source:** [SWE-AGILE: A Software Agent Framework for Efficiently Managing Dynamic Reasoning Context](https://arxiv.org/abs/2604.11716) · [PDF, inspected version](https://arxiv.org/pdf/2604.11716v1)

**Method.** Retains recent detailed reasoning and compresses older reasoning into concise digests in a trained-agent setup.

**Evidence and protocol.** Abstract describes a 7B–8B setting using 2.2k trajectories and 896 tasks on SWE-bench Verified.

**Limitations.** Architecture depends on accessible/generated reasoning during training; cannot assume hidden API reasoning can be manipulated.

**MERA transfer—our analysis.** Transfer the evidence-state principle to public observations and decisions; keep original tool artifacts.

**Implementation / ablation—our proposal.** Compare observation-state summaries with full history; test whether negative evidence survives long trajectories.

**Metadata caution.** Repository news claims February 2026 acceptance; arXiv first submission is April 2026. No unverified venue date is used as evidence.

## 19. Evaluating AGENTS.md: Are Repository-Level Context Files Helpful for Coding Agents?

**ID:** `arch-agents-md` · **Year:** 2026 · **Reading depth:** full_text_sections: overview, setup rationale, CTXbench construction; latest abstract.

**Source:** [Evaluating AGENTS.md: Are Repository-Level Context Files Helpful for Coding Agents?](https://arxiv.org/abs/2602.11988) · [PDF, inspected version](https://arxiv.org/pdf/2602.11988v3)

**Method.** Controlled comparisons examine generated/developer context files, absent context, and agent behavior.

**Evidence and protocol.** Latest abstract finds no general success improvement and over 20% average inference-cost increase; CTXbench has 138 Python instances.

**Limitations.** Version matters: v3 names CTXbench, while older summaries may say AGENTbench. Findings do not mean all project instructions are useless.

**MERA transfer—our analysis.** Keep nonstandard factual guidance, avoid redundant repository essays, and validate additions empirically.

**Implementation / ablation—our proposal.** No added context versus concise commands/conventions versus generic overview, under fixed budgets.

## 20. Beyond the Model: Demystifying Harness Effects in Software Engineering Agents

**ID:** `arch-nanoharness` · **Year:** 2026 · **Reading depth:** full_text_sections: introduction, study design, component definitions; abstract findings.

**Source:** [Beyond the Model: Demystifying Harness Effects in Software Engineering Agents](https://arxiv.org/abs/2609.32459) · [PDF, inspected version](https://arxiv.org/pdf/2609.32459v1)

**Method.** Compares harnesses across model/task combinations and decomposes five components in NanoHarness.

**Evidence and protocol.** Ten models across SWE-bench Pro, ProgramBench, and GitTaskBench; component ablations focus on ProgramBench.

**Limitations.** Fresh preprint, not independently replicated here. Component conclusions on repository generation may not transfer to issue repair.

**MERA transfer—our analysis.** Treat model capability and task type as interacting factors; prefer targeted rather than generic specialist agents.

**Implementation / ablation—our proposal.** Factorial model-strength × harness × language study; equal budgets and explicit failure categories.

## Reading priorities after this pass

1. Audit full experimental tables and prompts for the chosen implementation candidates before copying any hyperparameter.
2. Read the complete SWE-Pruner, SWE-Pruner Pro, and SWE-AGILE experimental sections if a trained context-management branch is selected.
3. Inspect exact current implementation commits, model licenses, and training-data overlap for any learned specialist.
4. Re-check the latest architecture papers immediately before freezing the private-stage harness.
5. Maintain a separate paper-version archive and do not silently substitute a newer paper for the cited experiment.

## Search scope and exclusions

Primary arXiv pages/full-text HTML, author/project repositories, and Aider official documentation were used. Search-engine snippets and secondary explainers were discovery aids only. Another unrelated medical MAGIS and unrelated RepoLens products appeared in searches and were excluded. No task-specific issue or fix search was performed. The archive contains the papers corresponding to these records, not benchmark solutions.
