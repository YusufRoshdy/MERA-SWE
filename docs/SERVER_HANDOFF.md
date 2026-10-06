# Continue with Codex on the server

Start from the repository root and read `AGENTS.md`, `README.md`, and
`CONTRIBUTING.md`. The reusable implementation is in `src/mera_swe`; frozen
laptop experiments are intentionally not included in Git.

## New experiments

1. Clone with submodules and run `bash scripts/setup.sh`.
2. Put credentials into the server's private `.env`; do not ask Codex to print them.
3. Run `uv run --locked mera-swe doctor` and the default three-task pilot.
4. Run a full experiment under tmux with a unique run ID and sufficient server
   resources. Eight tasks require at least 16 cores and 32 GB RAM plus overhead.
5. Check the summaries and validation reports before uploading `submission.zip`.

Suggested prompt for Codex on the server:

> Read the repository instructions, verify the pinned environment, and run a
> three-task GPT-6 Luna pilot through LiteLLM using my local .env. If it passes
> infrastructure checks, run all 49 tasks with the verified profile and eight
> concurrent tasks under tmux. Preserve one model attempt per task, use only
> provable pre-query recovery, and validate the original submission archive.

## Retained laptop experiment

`exp-005-luna-verified-parallel` has 49 finished Luna attempts. The original job
has 48 grading results, 19 passes, and one `VerifierTimeoutError` for `php-003`.
The saved patch is 1543 bytes, SHA-256
`d04d60ab2b8d729e6a9c8717e17b520c53a2c5f01ff0b8040a8dd149e6697cd0`.

A grader-only replay runs separately on the laptop, with no further API calls.
Its files are under the local experiment's
`recovery/php-003-grading-replay/` directory. It uses native Harbor `source_trial`
provenance, restores the unchanged patch into a fresh container, and runs the
unchanged official grading suite. The adapter selects a separate verifier image,
includes the original tests in that image, and allows 7200 seconds for grading
because the laptop emulates amd64. This extended-limit replay is a diagnostic;
it does not rewrite the original job or make it pass the original-run validator.

To continue that particular grading step on the server, transfer the original
`php-003` trial and the grading replay directory privately, preserving their
contents and hashes. Update the replay's local absolute paths for the server in
a new configuration and preserve the laptop configuration as provenance. Do not
retry Luna or substitute a regrade trial for the original model attempt. A fresh
server clone alone cannot access the laptop's ignored artifacts.

An ignored private transfer ZIP, `artifacts/php-003-grading-handoff.zip`, contains
the original single trial, the replay task adapter, and content hashes. Transfer
it privately, then run:

```bash
unzip php-003-grading-handoff.zip -d artifacts/php-003
uv run --locked python scripts/replay_saved_patch.py \
  --bundle artifacts/php-003 --run-id server-grade-001
```

This helper verifies the transferred hashes, creates a new native grading trial,
and uses the original 3600-second grading limit by default. It does not use `.env`
or call Luna. Grade results go inside the bundle's `grading-results/` directory.
Do not give this grading bundle to a solving agent; it includes verifier inputs.

The first submitted baseline and its ZIP are also retained locally; their reported
challenge score was 0.449. The source repository contains their ledger entries,
not their raw outputs or credentials.
