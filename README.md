# MERA-SWE

The latest user-reported successful Stage 2 submission is preserved in
[`stage2/`](stage2/README.md): Muse-Glimmer-30B served by vLLM and a custom
host-side agent with OpenCode-style tools. Its source files are unchanged from
the imported archive; the import manifest records their hashes. The harness
and Luna results documented below describe the earlier Stage 1 workflow.

Team experiments for the SWE-MERA Challenge. This repository provides a portable
Harbor launcher, pinned Mini SWE Agent installation, Luna profiles, visible
verification, submission validation, and a small experiment ledger.

The public dataset is a Git submodule pinned to
`a66dec902ecf72d614bd96a3fa0d4ded857ffef7`: 49 tasks, comprising 18 Go,
16 Python, and 15 PHP tasks. Each run gives each task one fresh agent attempt.
The first submitted GPT-6 Luna baseline passed 23/49 locally; the user reported a
challenge score of **0.449**. The latest verification/retry experiment received a
user-reported online score of **0.4082** (20/49), two tasks below the first online
baseline. See [the experiment ledger](experiments/README.md) for local grading
differences and provenance.

## Server setup

Use a Linux x86_64 server with Docker running, Git, and uv >= 0.8.0. The upstream
minimum is 60 GB free disk, two CPU cores and 4 GB RAM per concurrent task.
For eight tasks, provide at least 16 CPU cores and 32 GB RAM plus host overhead;
120 GB free disk gives more room for images and artifacts. Docker must support
Harbor's network-policy enforcement. The online doctor runs its probe.

```bash
git clone --recurse-submodules git@github.com:YusufRoshdy/MERA-SWE.git
cd MERA-SWE
bash scripts/setup.sh
cp .env.example .env
chmod 600 .env
```

Edit `.env` and set `LITELLM_BASE_URL` and `LITELLM_API_KEY`. The base must be an
HTTPS OpenAI-compatible `/v1` endpoint supporting `/responses` and `/models`.
Luna is called through LiteLLM using the exact `gpt-6-luna` alias. Set
`provider: openai` in a copied profile to use the separate OpenAI variables.
Each team member supplies their own credentials; they are never committed.

```bash
uv run --locked mera-swe doctor
uv run --locked mera-swe run --config configs/luna-verified.yaml \
  --run-id yusuf-luna-pilot
```

The default pilot runs `go-001`, `py-001`, and `php-001`. Select exact tasks with
`--tasks go-001 py-001`. Use `--dry-run` to inspect a configuration without reading
credentials, writing artifacts, using Docker, or contacting the API.

## Full experiments

Run a long experiment inside `tmux` so an SSH disconnection does not stop it:

```bash
tmux new -s mera-luna
uv run --locked mera-swe run --config configs/luna-verified.yaml \
  --run-id yusuf-luna-verified-001 --full --concurrency 8
```

Detach with Ctrl-B then D; reconnect with `tmux attach -t mera-luna`. Keep the
server running and connected to the API. A lost client connection is harmless
inside tmux. A server API outage consumes the task's time limit, so prolonged
outages can still fail tasks. Eight-way concurrency does not guarantee a run
finishes within two hours: first-run image/package installation and large test
suites can dominate. Apple Silicon must emulate these amd64 task images.

| Profile | Behavior |
| --- | --- |
| `configs/luna-baseline.yaml` | Standard Mini workflow; medium reasoning; eight concurrent tasks by default |
| `configs/luna-verified.yaml` | Agent-selected visible checks; up to four review rounds, including three repairs; same-attempt connection recovery |

Both profiles retain one attempt per task, zero automatic task retries, 3600-second
agent/verifier limits, 16,384 maximum output tokens per request, and 15 transient
request retries per cycle. Use `--concurrency 1` to match the original baseline's
concurrency. A $0.60 per-task threshold is a **soft estimate**, not a spending cap;
a request can overshoot it and proxy billing can differ. The bundled price
registry is a historical snapshot, not a current provider quotation. To use a
different model, copy a profile and provide `model_registry: path/to/prices.json`
with LiteLLM-compatible price metadata for that alias.

Official verifier feedback is withheld from the solving agent. A visible check
passing does not imply the official hidden tests will pass. The task submodule
and benchmark network restrictions remain unchanged.

## Results, recovery, and submission

```bash
uv run --locked mera-swe status yusuf-luna-verified-001
uv run --locked mera-swe resume yusuf-luna-verified-001 --audit-only
uv run --locked mera-swe resume yusuf-luna-verified-001
uv run --locked mera-swe finalize yusuf-luna-verified-001
```

Each unique run lives in ignored `runs/<run-id>/`. Reusing a run ID is refused.
The directory contains configuration, source/task hashes, native Harbor results,
trajectories, a console log, summaries, and validation reports. Completion is
checked from recorded artifacts, including infrastructure failures. An incomplete
evaluation has no overall pass@1.

`resume` snapshots the original job and only retries provable provisioning failures
before any agent execution. It refuses failures with possible model usage, including
grader timeouts. It checks that retained completed trials remain byte-for-byte
unchanged. Recovery is intentionally conservative; ambiguous interruptions require
inspection, not an automatic extra attempt. These commands operate on the same
server checkout; moving unfinished jobs between machines requires rebasing the
absolute paths recorded by Harbor and an explicit provenance audit.

A successful full 49-task run is automatically validated and packaged as
`runs/<run-id>/submission.zip`; a pilot is never packaged. The validator checks
one-attempt provenance, model identity and medium reasoning, native and ATIF
trajectories, usage/cost accounting, official patch collection, and ZIP contents.
It rejects regrade output as an original model run. Original results are preserved
when validation fails. Packaging does not upload anything to the challenge.

```bash
uv run --locked mera-swe validate runs/yusuf-luna-verified-001/jobs/yusuf-luna-verified-001 \
  --zip runs/yusuf-luna-verified-001/submission.zip
```

## Development and research

The host and task-agent runtimes pin Python 3.12.11, Harbor 0.22.0, Mini SWE Agent
2.4.6, LiteLLM 1.98.0, and OpenAI SDK 2.54.0. `uv.lock` fixes host dependencies;
the agent installer uses the exported constraints in
`src/mera_swe/assets/agent-constraints.txt`. After dependency changes, regenerate
them with:

```bash
uv lock
uv export --locked --no-dev --no-emit-project --no-hashes --no-header --no-annotate \
  --output-file src/mera_swe/assets/agent-constraints.txt
uv run --locked pytest
```

The tests use synthetic jobs, mocked API calls, and small local repositories.
They do not run benchmark agents or query a paid model. GitHub CI also checks
both full-run configurations without credentials. Read
[CONTRIBUTING.md](CONTRIBUTING.md) before recording team experiments.

The [research dossier](research/2026-10-03/README.md) contains the strategy,
approach catalog, reading logs, and bibliography. Downloaded paper PDFs and source
archives remain local and are excluded from Git; some dossier links point to those
local materials. Original local experiment artifacts are also preserved outside
the shared repository.

Upstream references: [challenge starter](https://github.com/MERA-Evaluation/SWE-MERA-CHALLENGE),
[Harbor](https://github.com/laude-institute/harbor),
[Mini SWE Agent](https://github.com/SWE-agent/mini-swe-agent).
See [third-party notices](THIRD_PARTY_NOTICES.md) for the adapted Mini configuration.
