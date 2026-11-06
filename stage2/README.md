# Stage 2 submission snapshot

Imported on 7 November 2026 from the user's `submission.zip`, identified by the
user as the latest successful Stage 2 submission. The ZIP contains source and
configuration, not an evaluation report: its leaderboard score, solved-task
count, actual runtime, and evaluator hardware cannot be recovered from it.

All nine files extracted from the archive are preserved byte-for-byte, including
the executable bit on `inference/test.sh`. `import-manifest.json` records the
archive SHA-256 and each file's hash. This README and the manifest are import
documentation and are not part of the submission payload.

## Contents and execution

| File | Role |
| --- | --- |
| `submission.yaml` | Selects `custom_agent` and the served model alias `muse-glimmer-30b`. |
| `inference/Dockerfile` | Builds vLLM 0.31.0 with `meta-models/Muse-Glimmer-30B` weights downloaded into the image. |
| `inference/.dockerignore` | Includes only the Dockerfile in the inference build context. |
| `inference/test.sh` | Archived API/GPU smoke-check script; official evaluation supplies its own trusted copy. |
| `inference/README.md` | Archived inference interface documentation. |
| `custom_agent/react_bash_agent.py` | Exports `OpencodeAgent` as `ReactBashAgent` for the evaluator's fixed import path. |
| `custom_agent/opencode_agent.py` | Prompt, tool schemas, validation, and implementations of `read`, `write`, `edit`, `bash`, `grep`, and `glob`. |
| `custom_agent/host_agent_base.py` | Conversation loop, request retries, history compaction, time checks, usage tracking, and trajectory persistence. |
| `custom_agent/__init__.py` | Lazy export of the evaluator entry point. |

The agent is a Python implementation with OpenCode-style tools, rather than an
installed OpenCode CLI. It runs in Harbor's host process. Model requests use the
configured OpenAI-compatible endpoint; file operations and shell commands use
Harbor's task-environment API inside `/testbed`. Agent setup installs nothing in
the task container. File writes are transferred as base64 chunks.

The inference container listens on port 8000 and serves `/v1/models` and
`/v1/chat/completions`. Its configuration uses three data-parallel replicas,
FlashInfer, FP8 KV cache, prefix caching, a 131,072-token context, and at most 512
server sequences. Those are server settings, not a claim about the evaluator's
task concurrency. The model weights are downloaded during build, with Hugging
Face/Transformers offline modes enabled at runtime. The model download does not
pin a Hugging Face revision, so an identical source snapshot does not guarantee
an identical future image build.

## Agent defaults

| Setting | Archived value |
| --- | --- |
| Maximum agent steps | 100 |
| Maximum output tokens per model request | 4,096 |
| Temperature | 0.0 |
| Approximate prompt budget | 96,000 tokens, estimated from characters |
| Command / model-request timeout | 600 seconds each |
| Maximum attempts for a model request | 4, including the initial request |
| Consecutive tool-format errors before stopping | 3 |
| Internal wall-time guard | 1,560 seconds (26 minutes) |

The wall-time guard is checked between model/tool iterations; it does not
interrupt an in-flight model request at exactly 26 minutes. Harbor's external
timeout still governs the task. The archived comment about reserving verifier
time describes the author's intent, not a separately verified competition rule.

When history exceeds its approximate budget, older tool outputs are shortened,
then older turns are removed while retaining the system prompt and task. The
agent preserves model reasoning fields between requests and recovers from
malformed tool calls. Completion is detected from the output marker
`COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT`. Native traces are saved as
`opencode-trajectory.json`; reported cost is set to zero for local inference,
with token usage recorded separately.

## Packaging and validation

From the repository root, recreate a payload with the same file contents:

```bash
mkdir -p artifacts
(
  cd stage2
  zip -r ../artifacts/stage2-submission.zip submission.yaml custom_agent inference \
    -x '*/__pycache__/*' '*.pyc'
)
```

The ZIP container bytes need not match the original because ZIP timestamps and
compression metadata can differ; the file hashes should match the manifest.
Keep the archive, model weights, credentials, jobs, and trajectories out of Git.
The submission contains no participant runner: official evaluation supplies its
trusted runner and inference check. The archived test script is retained solely
to preserve the successful payload.

Import checks cover archive integrity, file hashes and modes, Python syntax and
entry-point import, shell syntax, model-alias consistency, and an offline tool
smoke check. The existing Stage 1 harness has its own test suite. A full model
build and GPU evaluation were not repeated during this import; the available
local Docker runtime is ARM64 and has no NVIDIA evaluation GPUs.
