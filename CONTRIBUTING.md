# Team experiments

Create a branch for harness changes. Copy a profile in `configs/`, change one
experimental factor at a time, and choose a unique run ID containing your name.
Record the profile, source commit, runtime, task coverage, errors, and local score.
The launcher records source and task hashes automatically. Commit profile changes
and a small results row; keep credentials, raw logs, trajectories, patches, and ZIPs
in private experiment storage outside Git.

Use a three-task pilot before spending on all 49 tasks. Each task gets one fresh
agent attempt. Request retries and repairs within that attempt are allowed by this
harness. A model attempt that returns a failing solution must remain in the results.
The `resume` command only accepts provable failures before agent execution and
snapshots the original job before Harbor resumes it. Grader-only diagnostics must
retain their own provenance and must not replace original model attempts.

Agents may use the issue, repository source, and visible tests. Do not put hidden
tests, reference patches, evaluator results, or previous solutions in agent prompts.
Keep the task submodule pinned and clean. Do not change benchmark limits or network
restrictions while presenting a run as directly comparable to the baseline.

Before a pull request:

```bash
uv run --locked pytest
uv run --locked mera-swe doctor --offline
uv run --locked mera-swe run --run-id config-check --full --dry-run
```

Explain the changed behavior, experimental hypothesis, and validation. A passing
visible verification round is separate from the official hidden-test reward.
Report incomplete evaluations as incomplete, with no overall pass@1.
