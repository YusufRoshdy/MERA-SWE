# Approach catalog and coverage map

This catalog is intended to cover the meaningful design space, including alternatives we do **not** recommend first. It is not a claim that every possible algorithm or paper has been enumerated. Methods overlap; rows are components, not independent products. Priorities are our judgments: **P0** baseline/reliability, **P1** first controlled experiments, **P2** conditional or later, **P3** long-term research. **C** marks branches requiring clarification of internal-search/multi-model rules.

Evidence and detailed source notes: [architectures](02_agent_architectures_and_localization.md), [verification](03_verification_search_and_ensembles.md), [training](04_training_data_and_models.md), [reading logs](reading_logs/README.md).

## 1. Diagnose and locate

| ID | Approach | When useful | Main limitation | Priority |
|---|---|---|---|---|
| L01 | Exact string/path/symbol search | Issue names APIs, errors or files | Misses indirect relationships | P0 |
| L02 | Stack-trace-guided navigation | Reproducible exception or crash | Symptom location may not be cause | P0 |
| L03 | Hierarchical file → symbol → line localization | Large repositories, bounded context | Early localization error constrains later repair | P1 |
| L04 | Lexical ranking/BM25 | Natural-language terms overlap source/docs | Synonyms and dynamic dispatch | P1 |
| L05 | Dense code/text retrieval | Semantic naming mismatch | Index cost and weak exactness | P2 |
| L06 | Hybrid lexical+dense retrieval | Mixed issue styles | Tuning and duplicate context | P2 |
| L07 | AST/symbol index | Structured navigation and definitions | Language/version support | P1 |
| L08 | Repository/call/dependency graph | Cross-file impact and callers | Missing dynamic edges appear authoritative | P1/P2 |
| L09 | Demand-driven graph expansion | Avoid full-repository graph cost | Still depends on extractor correctness | P1 |
| L10 | Runtime trace/coverage localization | Available reproducer and tests | Instrumentation overhead; not always reproducible | P1 |
| L11 | Spectrum-based fault localization | Several allowed failing/passing tests | Hidden evaluation tests cannot supply spectra | P2 |
| L12 | Program slicing/dataflow analysis | Localized state or value propagation | Scalability and language-specific tooling | P2 |
| L13 | Similar local implementations as repair ingredients | Repository conventions and duplicated behavior | Similarity is not equivalence | P1 |
| L14 | Version-matched docs and API retrieval | Unfamiliar dependency usage | Network/version mismatch; solution leakage boundary | P1 |
| L15 | Behavioral requirement extraction | Ambiguous or incomplete report | Invented requirements | P1 |

## 2. Manage reasoning, context and tools

| ID | Approach | When useful | Main limitation | Priority |
|---|---|---|---|---|
| A01 | Minimal terminal agent | Portable strong baseline | Weak models may need interface guidance | P0 |
| A02 | Rich agent-computer interface | Frequent navigation/edit mistakes | Tool burden and model mismatch | P1 |
| A03 | Fixed staged pipeline | Predictable localization/edit/validate flow | Inflexible on unusual tasks | P1 |
| A04 | Finite-state controller | Enforce valid tool/state transitions | Overconstrains useful exploration | P1 |
| A05 | Plan then execute | Multi-file coordinated changes | Plans can become stale | P1 |
| A06 | Reactive action/observation loop | Fast adaptive debugging | Repetition and context drift | P0 |
| A07 | Periodic reflection/self-critique | Detect wrong reasoning | Rephrases the same misconception | P2 |
| A08 | Contradiction-triggered diagnosis revision | Evidence conflicts with current hypothesis | Reliable trigger is difficult | P1 |
| A09 | Transcript summarization | Long trajectories | Loses exceptions and provenance | P1 |
| A10 | Structured evidence memory with invalidation | Preserve grounded facts across edits | Extraction/invalidation errors | P1 |
| A11 | Context pruning | Large tool outputs/repositories | Drops decisive evidence | P1 |
| A12 | Prompt caching and tool-output caching | Repeated stable context | Provider support, stale results | P1 |
| A13 | General procedural skills | Recurring tool/framework workflows | Extra text can hurt; version dependence | P2 |
| A14 | Selective version-aware skills | Specific missing expertise | Retrieval false positives | P1/P2 |
| A15 | Cross-task experiential memory | Repeated external training failures | Private-data leakage and overfitting | P2/C |
| A16 | Read-only specialist critique | Semantic/API/regression review | Correlated errors and latency | P2/C |
| A17 | Multi-agent division by file/function | Independent implementation components | Integration conflicts, duplicated assumptions | P2/C |
| A18 | Debate/consensus | Compare competing interpretations | Majority confidence is not correctness | P2/C |

## 3. Generate and improve a patch

| ID | Approach | When useful | Main limitation | Priority |
|---|---|---|---|---|
| P01 | Direct localized edit | Well-understood small issue | Incomplete scope | P0 |
| P02 | Structured search/replace or patch tools | Reliable edit mechanics | Ambiguous match and stale context | P0 |
| P03 | Compiler/type-check-guided repair | Strong diagnostic signal | Dynamic defects remain invisible | P1 |
| P04 | Iterative repair from allowed execution feedback | Most repository issues | Overfits visible tests | P0 |
| P05 | Local repair templates | Common null/boundary/condition mistakes | Limited expressiveness | P2 |
| P06 | Local code ingredient reuse | Established project idioms | Imports hidden assumptions | P1 |
| P07 | Constraint/symbolic synthesis for a small expression | Precise local specification | Expensive/limited language semantics | P3 |
| P08 | Evolutionary/search-based repair | Finite mutation space and trusted tests | Huge search, overfitting, attempt policy | P3/C |
| P09 | Multiple fault-hypothesis branches | Ambiguous root cause | Selection and total resource cost | P2/C |
| P10 | MCTS/beam search | Long-horizon decisions with usable value signal | Value-model error compounds | P3/C |
| P11 | Multi-model candidate diversity | Complementary model errors | Expensive and often correlated | P2/C |
| P12 | Patch minimization | Remove irrelevant changes after repair | May remove necessary generalization | P1 |
| P13 | Learned edit distribution/SFT specialist | Repeated issue family | Data support and transfer | P2 |
| P14 | Model fine-tuning/RL for full trajectories | Learn tool use and long-horizon behavior | High data/compute burden | P3 |

## 4. Validate and select

| ID | Approach | When useful | Main limitation | Priority |
|---|---|---|---|---|
| V01 | Parse/build and focused existing tests | Cheap early defect detection | Does not establish semantics | P0 |
| V02 | Reproduction before and after repair | Verify issue addressed for right reason | Expensive/unavailable reproducer | P1 |
| V03 | Change-impact-based regression checks | Large suites under time caps | Unsound impact analysis misses dependencies | P1 |
| V04 | Full allowed regression suite | Adequate runtime | Long/flaky/environment-sensitive suites | P1 |
| V05 | Requirement-derived new tests | Coverage gaps | Wrong expectation/oracle | P1 |
| V06 | Property-based testing | Invariants and broad input classes | Valid property must be established | P2 |
| V07 | Metamorphic testing | No exact oracle but known relation | Plausible relation may be invalid | P2 |
| V08 | Differential testing | Trusted independent implementation/version | Behavior differences may be intentional | P2 |
| V09 | Fuzzing | Parsers, serialization, boundary cases | Crashes easier to detect than semantic errors | P2 |
| V10 | Mutation testing of new tests | Assess whether tests distinguish errors | Mutant kills do not prove correct oracle | P2 |
| V11 | Independent LLM critic/rubric | Detect omissions not caught by tests | Bias, inconsistency and correlated mistakes | P2/C |
| V12 | Learned patch ranker | Reusable external correctness labels | Distribution shift/benchmark artifacts | P2/C |
| V13 | Test-conditioned candidate ranking | Different candidates fail different checks | Tests may share wrong assumptions | P2/C |
| V14 | Semantic clustering/consistency voting | Remove near-duplicate candidates | Majority can still be wrong | P2/C |
| V15 | Formal proof/refinement checking | Small precise critical component | Specification/integration cost | P3 |
| V16 | Independent human semantic audit | Publication ground-truth assessment | Cost, subjectivity, evaluator leakage | P1 for paper, not agent solve |

## 5. Data, training, allocation and execution

| ID | Approach | When useful | Main limitation | Priority |
|---|---|---|---|---|
| D01 | Distillation of successful external trajectories | Efficient smaller agent | Teacher mistakes and selection bias | P2 |
| D02 | SFT with soft/partial verification | Scalable data when full verification costly | Noisy correctness signal | P2 |
| D03 | Preference training of patches or trajectories | Relative quality labels | Preference is not functional correctness | P2 |
| D04 | Execution-reward RL | Grounded feedback | Reward hacking, long-horizon cost | P3 |
| D05 | Mutation/synthetic bug generation | Scale environments | Unrealistic bug distribution | P2 |
| D06 | Self-play bug injection and repair | Adaptive difficulty | Closed-world collapse and weak tests | P3 |
| D07 | Failure-targeted curriculum | Address observed skill gaps | Validation-set overfitting | P2/P3 |
| D08 | Language-balanced or leave-language-out training | Hidden-language transfer | Balance alone does not teach semantics | P2 |
| D09 | Repository expert/adapters | Recurrent repository deployment | Weak fit to unseen repositories | P3 |
| B01 | Static model routing before each trial | Observable task/model fit | Small-sample overfitting; confirm private execution arrangement | P2 |
| B02 | Dynamic model escalation | Detect insufficient capability | May become an independent retry | P2/C |
| B03 | Adaptive time/token allocation | Varying task difficulty | Difficulty prediction error | P1 |
| B04 | Early stop when evidence sufficient | Save compute on solved tasks | False confidence | P1 |
| B05 | Batched/cached setup | Reduce infrastructure cost | Mutable or stale environments | P0 |
| B06 | Provider/schema compatibility layer | Reuse models/harnesses | Silent semantic differences | P0 |
| B07 | Native amd64 execution | Avoid emulation timeouts | Host cost/access | P0/P1 |
| B08 | Reproducible logging and provenance | Valid competition and paper artifact | Storage and credentials in logs | P0 |

## 6. Classical repair: what remains useful

[GenProg](https://clairelegoues.com/assets/papers/genprog12tse.pdf) illustrates generate-and-validate evolutionary repair with test-based fitness and patch reduction. [Prophet](https://people.csail.mit.edu/fanl/papers/prophet-popl16.pdf) learns a prior over candidate patches. [Angelix](https://www.jooyongyi.com/papers/ICSE16.pdf) uses symbolic analysis and synthesis, while [Nopol](https://arxiv.org/abs/1811.04211) targets Java conditional repairs. These are historical foundations, not current MERA score leaders.

**Our transfer judgment:** their component ideas remain useful—restricted search spaces, learned patch priors, local synthesis, minimality, and explicit distinction between plausible and correct patches. Whole-system reuse is less attractive: target languages and toolchains differ, some methods assume failing tests supplied to the repair engine, and large search may conflict with the competition's attempt semantics. A Python/PHP/Go agent should not invoke a C or Java repair system as if it were a generic solver.

A viable hybrid is to let an LLM localize a small expression and infer a candidate contract, then invoke bounded synthesis or property checking. The contract remains a hypothesis until grounded in the issue and repository. A proof relative to an invented contract does not prove the issue was repaired. This is a longer-term research branch unless baseline traces show many narrowly expressible defects.

## 7. Coverage gaps worth tracking

This review emphasizes repository issue resolution. Security vulnerability repair, performance optimization, visual UI changes, migration and dependency updates have useful techniques but different acceptance criteria. Import their techniques only after checking task relevance. The competition's extra languages are unknown, so language-specific recommendations are provisional.

No research dossier can freeze a fast-moving field permanently. Before major experimentation or a paper submission, update the exact model/harness versions and nearest methods; preserve this dated snapshot so later changes are distinguishable from the evidence used for the original decisions.
