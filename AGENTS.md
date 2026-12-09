# Working in this repository

- Follow `CONTRIBUTING.md` and the pinned upstream challenge instructions.
- Keep `.env`, credentials, runtime environments, task outputs, downloaded papers,
  and submission archives out of Git. Never print keys or raw provider exceptions.
- Keep personal server handoff notes and private transfer bundles in ignored
  `artifacts/`, outside the shared Git history.
- Do not alter frozen local experiments under `experiments/exp-*`.
- Reusable source lives in `src/mera_swe`; profiles live in `configs`; new runs
  belong in ignored `runs/<unique-run-id>` directories.
- Preserve one fresh model attempt per task, including unsuccessful attempts.
  Do not automatically retry after possible model execution or feed evaluator
  results, hidden tests, reference patches, or past solutions to solving agents.
- Keep the upstream submodule clean at its recorded commit. Inspection of grading
  plumbing for infrastructure fixes must not become task-specific solver advice.
- Verify harness changes with `uv run --locked pytest` and offline CLI checks.
  API calls that generate model output incur costs; use synthetic mocks for tests.
