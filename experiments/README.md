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
All 49 attempts finished; 48 have grading results, with 19 passes. `php-003`
hit the verifier timeout. A saved-patch grading replay is recorded separately on
the laptop. Until that replay finishes, no complete second score is reported.
The new team profiles use the repaired dependency pins. The original first run
used concurrency one; choose `--concurrency 1` to retain that setting.
