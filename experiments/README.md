# Experiment ledger

`results.csv` records shared experiment metadata. New runtime artifacts go in
`runs/<run-id>/`, which is excluded from Git. Store artifacts privately and record
their location and hashes in your own run record.

The original local experiments remain on the owner's laptop and are excluded from
this repository. The submitted first baseline used Harbor 0.22.0, Mini SWE Agent
2.4.6, GPT-6 Luna medium reasoning, one attempt per task, and one concurrent task.
It passed 23/49 locally. The user reported the challenge score as **0.449**.

The second retained experiment used eight concurrent tasks, request retries,
visible verification, and up to three repair cycles within each model attempt.
All 49 attempts finished; the original job has 48 grading results, with 19 passes.
`php-003` hit the verifier timeout. A separate saved-patch grading replay finished
with reward 0; the original job and its missing reward remain unchanged. The
user reported the submitted run's online challenge score as **0.4082** on
6 October 2026, corresponding to **20/49** tasks. This is two tasks below the
first baseline's reported online result, 22/49 (0.449 rounded).

The separate grading replay used the unchanged patch and official test suite,
with a 7200-second grading limit for local amd64 emulation. Its result is
diagnostic evidence, not a replacement for the original timed-out trial. The
ledger therefore retains 48 original local evaluations and leaves the original
local pass@1 blank. Aggregate online feedback cannot identify which task accounts
for the difference between 19 local passes and 20 online passes.

Compared with the first baseline's local grading, this run gained `php-014` and
lost `go-018`, `php-007`, `php-008`, `py-007`, and `py-009`. Those are local
comparisons; per-task online results have not been supplied. Multiple factors
changed between the runs, so the score drop does not isolate the effect of
verification, retries, concurrency, or model sampling.
The new team profiles use the repaired dependency pins. The original first run
used concurrency one; choose `--concurrency 1` to retain that setting.
