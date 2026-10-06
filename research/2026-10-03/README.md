# SWE-MERA research dossier

**Research date: 3 October 2026.** This dossier investigates how to win the SWE MERA Challenge while developing a publishable result. It contains source-grounded reviews, an extensive approach catalog, combinations, a practical system proposal, detailed experiments, publication hypotheses and a local paper library.

Start with the [strategy brief](00_strategy_brief.md). The principal recommendation is a reliable, portable agent with grounded evidence tracking and selective validation, followed by measured extensions. This is a recommendation to test, not a claim of demonstrated challenge performance.

## Chapters

| File | What it answers |
|---|---|
| [00 — Strategy brief](00_strategy_brief.md) | What should we build first, and why? |
| [01 — Challenge rules and target](01_challenge_rules_and_competitive_target.md) | What counts as winning, what is permitted, and what remains unclear? |
| [02 — Architectures and localization](02_agent_architectures_and_localization.md) | Which agent designs, retrieval methods and context policies are worth testing? |
| [03 — Verification, search and ensembles](03_verification_search_and_ensembles.md) | How can tests, review, selection and extra compute help or hurt? |
| [04 — Training, data and models](04_training_data_and_models.md) | When do SFT, RL, synthesis, memory and specialist models make sense? |
| [05 — Evaluation and publication](05_evaluation_and_publication.md) | How do we avoid misleading results and design a credible paper? |
| [06 — Combinations](06_combinations_and_recommended_system.md) | Which components should be combined, in what order, and with which controls? |
| [07 — Experiment plan](07_experiment_plan_and_decision_gates.md) | What runs, gates, statistics and calendar phases are needed? |
| [08 — Research prospects](08_research_prospects.md) | Which ten research theses are promising, and what would falsify them? |
| [09 — Approach catalog](09_approach_catalog.md) | What is the broader design space, including lower-priority alternatives? |
| [10 — Implementation blueprint](10_implementation_blueprint.md) | How should the first prototype handle tools, state, validation and provenance? |

## Evidence and reusable artifacts

- [Reading log index](reading_logs/README.md): four logs with actual reading-depth labels, limitations and actionable follow-ups.
- [Bibliography and source index](BIBLIOGRAPHY.md): primary links, record IDs and versions; [BibTeX](references.bib) and [bibliographic notes](bibliography_notes.md).
- [Paper library](papers/README.md): local PDF/HTML archive coverage, integrity checks and download limitations.
- [Unified source catalog](sources/source_catalog.json): structured records with provenance and duplicate-family grouping.
- [Public task metadata](sources/task_metadata.json): non-solution metadata extracted from the pinned starter.
- [Experiment manifest template](templates/experiment_manifest.json) and [evidence template](templates/evidence_record.json).
- [Research method and completion audit](RESEARCH_METHOD_AND_AUDIT.md): scope, exclusions, verification and remaining uncertainties.

## How to interpret this dossier

**Verified source fact** means a primary source or the pinned local starter was checked. **Author-reported result** means we inspected the published claim but did not reproduce the experiment. **Our inference** transfers evidence to MERA. **Proposal/hypothesis** means a design that still needs testing.

Scores from different benchmarks, models, task subsets, candidate counts and information-access protocols are not ranked as if they were directly comparable. The report explicitly highlights oracle localization, evaluation-test access, selected-best versus single-trajectory metrics, historical cost estimates and language limitations.

The source library is a targeted deep review, not a formally exhaustive systematic review of all papers ever published. Its coverage includes foundational work and relevant 2026 preprints available by the research date. Version-specific evidence and honest reading labels matter more than raw paper counts.

## Current project state

The research task did not run models, install Harbor dependencies, rent compute, spend API budget, contact organizers, or submit a competition entry. The official starter was left unchanged. Gold fixes, example-submission patches and evaluation test artifacts were not read as part of this research. Implementation and model benchmarking are the next work phase, with a detailed plan now available.
