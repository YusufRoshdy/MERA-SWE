#!/usr/bin/env python3
"""Read-only validation of an original Harbor 0.22.0 SWE-MERA job.

Run with Python 3.12. Only public dataset metadata and run artifacts are read;
no Task objects are instantiated and no benchmark tests/solutions are read.
Harbor writes configs with exclude_defaults=True, so omitted defaults matter.
The persisted job result intentionally omits trial_results in Harbor 0.22.0.
This checks recorded evidence, not authenticity or semantic patch correctness.
"""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import tomllib
from typing import Any
from uuid import UUID
import zipfile


WORKSPACE = Path(__file__).resolve().parents[2]
DEFAULT_DATASET = WORKSPACE / "upstream/SWE-MERA-CHALLENGE/dataset.toml"
PATCH = "artifacts/logs/artifacts/model_patch.diff"
LANGUAGES = {"go": "Go", "py": "Python", "php": "PHP"}
EXPECTED_COUNTS = {"Go": 18, "Python": 16, "PHP": 15}


def short_name(value: Any) -> str:
    return str(value or "").rstrip("/").rsplit("/", 1)[-1]


def task_name(config: dict) -> str:
    return short_name(config.get("name") or config.get("path"))


def digest_file(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


class Validator:
    def __init__(self, job: Path, dataset: Path, expected_model: str):
        self.job = job.resolve()
        self.dataset = dataset
        self.expected_model = expected_model
        self.job_finished: bool | None = None
        self.errors: list[dict] = []
        self.warnings: list[dict] = []

    def error(self, code: str, location: str, detail: str, kind="invalid"):
        self.errors.append(dict(code=code, location=location, detail=detail, kind=kind))

    def read_json(self, relative: str, expected_type=dict) -> Any:
        path = self.job / relative
        if not self.file(relative):
            return expected_type()
        try:
            value = json.loads(path.read_text())
            if not isinstance(value, expected_type):
                raise ValueError(f"expected {expected_type.__name__}")
            return value
        except (OSError, ValueError) as exc:
            self.error("invalid_json", relative, str(exc))
            return expected_type()

    def file(self, relative: str, nonempty=False) -> bool:
        path = self.job / relative
        if not path.resolve().is_relative_to(self.job):
            self.error("outside_job", relative, "Run artifact path escapes the original job")
            return False
        # Do not follow externally supplied symlink components.
        if any(p.is_symlink() for p in [path, *path.parents] if p != self.job.parent):
            self.error("symlink", relative, "Expected retained regular file")
            return False
        if not path.is_file():
            self.error("missing_file", relative, "Required run artifact missing", "unfinished")
            return False
        if nonempty and path.stat().st_size == 0:
            self.error("empty_file", relative, "Required evidence is empty")
            return False
        return True

    def equal(self, actual, expected, location, code="inconsistent"):
        if actual != expected:
            self.error(code, location, f"Expected {expected!r}; recorded {actual!r}")

    def timing(self, value: dict, location: str):
        if not isinstance(value, dict):
            value = {}
        start, finish = value.get("started_at"), value.get("finished_at")
        if not start or not finish:
            self.error("unfinished", location, "Missing started_at or finished_at", "unfinished")
            return
        try:
            if datetime.fromisoformat(finish) < datetime.fromisoformat(start):
                raise ValueError("finished_at precedes started_at")
        except (TypeError, ValueError) as exc:
            self.error("invalid_timing", location, str(exc))

    def uuid(self, value, location):
        try:
            UUID(str(value))
        except (ValueError, TypeError):
            self.error("invalid_id", location, "Expected recorded UUID")

    def original_config(self, cfg: dict, location: str):
        if cfg.get("install_only", False) or cfg.get("source_trial") or cfg.get("source_jobs"):
            self.error("not_original_run", location, "Install-only/regrade output cannot be an original agent run")
        if cfg.get("verifier", {}).get("disable", False):
            self.error("verification_disabled", location, "Actual verification is required")
        if cfg.get("agent", {}).get("load_trajectory"):
            self.error("loaded_trajectory", location, "A fresh single attempt is required")

    def agent(self, cfg: dict, location: str):
        model = cfg.get("model_name")
        self.equal(model, self.expected_model, location + ".model_name", "wrong_model")
        if not (cfg.get("name") or cfg.get("import_path")) or cfg.get("name") == "oracle":
            self.error("agent_provenance", location, "Expected recorded non-oracle agent identity")

    def exact_tasks(self, names: list[str], expected: set[str], location: str):
        counts = Counter(names)
        duplicates = sorted(name for name, count in counts.items() if count > 1)
        missing, extra = sorted(expected - counts.keys()), sorted(counts.keys() - expected)
        if duplicates or missing or extra:
            self.error("task_set", location,
                       f"missing={missing}; extra={extra}; duplicates={duplicates}")

    def validate(self, archive: Path | None = None) -> dict:
        try:
            metadata = tomllib.loads(self.dataset.read_text())
            entries = metadata["tasks"]
            expected = {short_name(entry["name"]) for entry in entries}
            languages = {name: LANGUAGES[name.split("-")[0]] for name in expected}
            if len(expected) != 49 or len(entries) != 49 or dict(Counter(languages.values())) != EXPECTED_COUNTS:
                raise ValueError("Manifest must identify 49 unique tasks: 18 Go, 16 Python, 15 PHP")
        except (OSError, ValueError, KeyError, TypeError) as exc:
            self.error("dataset", str(self.dataset), str(exc))
            return self.report({}, {}, [], False, None)

        config = self.read_json("config.json")
        lock = self.read_json("lock.json")
        result = self.read_json("result.json")
        self.job_finished = bool(result.get("finished_at"))
        self.file("job.log")
        self.equal(lock.get("harbor", {}).get("version"), "0.22.0", "lock.harbor.version")
        attempts = config.get("n_attempts", 1)
        if type(attempts) is not int or attempts != 1:
            self.error("attempt_count", "config.n_attempts", "Expected exactly one attempt")
        for source, cfg in (("config", config), ("lock", lock)):
            self.equal(cfg.get("retry", {}).get("max_retries", 0), 0, source + ".retry.max_retries", "retries_enabled")
        self.original_config(config, "config")
        agents = config.get("agents", [])
        if not isinstance(agents, list) or len(agents) != 1:
            self.error("agent_count", "config.agents", "Expected exactly one recorded agent")
        else:
            self.agent(agents[0], "config.agents[0]")
        self.uuid(result.get("id"), "result.id")
        self.timing(result, "result")
        self.equal(result.get("n_total_trials"), 49, "result.n_total_trials")
        stats = result.get("stats", {})
        self.equal(stats.get("n_completed_trials"), 49, "result.stats.n_completed_trials")
        for field in ("n_running_trials", "n_pending_trials", "n_cancelled_trials", "n_retries"):
            self.equal(stats.get(field), 0, "result.stats." + field)

        lock_trials = lock.get("trials", [])
        lock_names = [task_name(item.get("task", {})) for item in lock_trials]
        self.exact_tasks(lock_names, expected, "lock.trials")
        lock_by_name = dict(zip(lock_names, lock_trials))
        dirs = sorted(p for p in self.job.iterdir() if p.is_dir()) if self.job.is_dir() else []
        self.equal(len(dirs), 49, "trial_directories")
        seen_names, records, ids = [], {}, []
        exceptions = {}
        for trial in dirs:
            prefix = trial.name + "/"
            cfg = self.read_json(prefix + "config.json")
            trial_lock = self.read_json(prefix + "lock.json")
            record = self.read_json(prefix + "result.json")
            name = short_name(record.get("task_name"))
            seen_names.append(name)
            ids.append(record.get("id"))
            self.uuid(record.get("id"), prefix + "result.id")
            self.equal(record.get("trial_name"), trial.name, prefix + "result.trial_name")
            self.equal(cfg.get("trial_name"), trial.name, prefix + "config.trial_name")
            self.equal(task_name(cfg.get("task", {})), name, prefix + "config.task")
            self.equal(task_name(trial_lock.get("task", {})), name, prefix + "lock.task")
            self.equal(cfg.get("job_id"), result.get("id"), prefix + "config.job_id")
            if trial_lock != lock_by_name.get(name):
                self.error("lock_mismatch", prefix + "lock.json", "Trial lock differs from job's resolved lock")
            digest = trial_lock.get("task", {}).get("digest", "")
            if not isinstance(digest, str) or not re.fullmatch(r"sha256:[0-9a-f]{64}", digest):
                self.error("missing_task_digest", prefix + "lock.task.digest", "Missing content digest")
            self.original_config(cfg, prefix + "config")
            self.original_config(trial_lock, prefix + "lock")
            self.agent(cfg.get("agent", {}), prefix + "config.agent")
            self.agent(trial_lock.get("agent", {}), prefix + "lock.agent")
            embedded = record.get("config", {})
            self.original_config(embedded, prefix + "result.config")
            for key in ("task", "trial_name", "job_id"):
                # Embedded result config retains defaults omitted by config.json.
                if key == "task":
                    self.equal(task_name(embedded.get(key, {})), name, prefix + "result.config.task")
                else:
                    self.equal(embedded.get(key), cfg.get(key), prefix + "result.config." + key)
            self.agent(embedded.get("agent", {}), prefix + "result.config.agent")
            if isinstance(agents, list) and len(agents) == 1:
                for source, agent in (("config", cfg.get("agent", {})),
                                      ("lock", trial_lock.get("agent", {})),
                                      ("result.config", embedded.get("agent", {}))):
                    for field in ("name", "import_path", "model_name"):
                        self.equal(agent.get(field), agents[0].get(field), prefix + source + ".agent." + field)
            info = record.get("agent_info", {})
            self.equal(info.get("name"), "mini-swe-agent", prefix + "result.agent_info.name", "wrong_agent")
            if not info.get("name") or not info.get("version"):
                self.error("agent_provenance", prefix + "result.agent_info", "Missing agent name/version")
            self.equal((info.get("model_info") or {}).get("name"), self.expected_model.split("/", 1)[-1],
                       prefix + "result.agent_info.model_info.name", "wrong_model")
            for phase in (None, "agent_execution", "verifier"):
                self.timing(record if phase is None else record.get(phase, {}), prefix + (phase or "result"))
            exception = record.get("exception_info")
            if exception:
                kind = exception.get("exception_type", "UnknownException")
                exceptions[trial.name] = kind
                if kind != "AgentTimeoutError":
                    self.error("trial_exception", prefix + "result.exception_info", kind, "infrastructure_failure")
                else:
                    self.warnings.append(dict(code="agent_timeout", location=trial.name,
                                              detail="Bounded agent attempt; completed verifier evidence still required"))
            rewards = (record.get("verifier_result") or {}).get("rewards") or {}
            reward = rewards.get("reward")
            if type(reward) not in (int, float) or reward not in (0, 1):
                self.error("missing_reward", prefix + "result.verifier_result", "Expected actual numeric binary reward", "infrastructure_failure")
            else:
                records[trial.name] = dict(task=name, reward=int(reward))
                reward_path = prefix + "verifier/reward.txt"
                if self.file(reward_path, nonempty=True):
                    try:
                        self.equal(float((self.job / reward_path).read_text().strip()), reward, reward_path)
                    except (OSError, ValueError):
                        self.error("invalid_reward_file", reward_path, "Expected numeric reward")
            self.file(prefix + "trial.log")
            self.file(prefix + PATCH)  # Empty diff is a valid unsuccessful agent attempt.
            manifest = self.read_json(prefix + "artifacts/manifest.json", list)
            if not any(isinstance(entry, dict) and entry.get("source") == "/logs/artifacts"
                       and entry.get("destination") == "artifacts/logs/artifacts"
                       and entry.get("status") == "ok" for entry in manifest):
                self.error("patch_collection", prefix + "artifacts/manifest.json", "No successful /logs/artifacts collection")
            self.trajectory(prefix, record)

        self.exact_tasks(seen_names, expected, "trial_results")
        if len(ids) != len(set(ids)):
            self.error("duplicate_trial_id", "trial_results", "Trial UUIDs must be unique")
        self.equal(stats.get("n_errored_trials"), len(exceptions), "result.stats.n_errored_trials")
        self.aggregate(stats.get("evals", {}), records, exceptions)
        if result.get("trial_results"):
            embedded_records = result["trial_results"]
            self.exact_tasks([short_name(r.get("task_name")) for r in embedded_records], expected, "result.trial_results")
            for item in embedded_records:
                trial_name = item.get("trial_name")
                if trial_name not in {path.name for path in dirs}:
                    self.error("unknown_embedded_trial", "result.trial_results", "Embedded trial is not a retained job trial")
                    continue
                actual = self.read_json(trial_name + "/result.json")
                if item != actual:
                    self.error("embedded_result_mismatch", "result.trial_results", "Embedded trial differs from retained result")
        job_valid = not self.errors
        archive_valid = self.archive(archive) if archive is not None else None
        return self.report(languages, records, exceptions, job_valid, archive_valid)

    def trajectory(self, prefix: str, record: dict):
        raw_path = prefix + "agent/mini-swe-agent.trajectory.json"
        raw = self.read_json(raw_path)
        info = raw.get("info") or {}
        self.equal(info.get("mini_version"), "2.4.6", raw_path + ".info.mini_version")
        model = (info.get("config") or {}).get("model") or {}
        self.equal(model.get("model_name"), self.expected_model, raw_path + ".info.config.model.model_name")
        if not str((info.get("config") or {}).get("model_type", "")).endswith(".LitellmResponseModel"):
            self.error("wrong_endpoint", raw_path, "Expected the Responses API model class")
        if (model.get("model_kwargs") or {}).get("reasoning", {}).get("effort") != "medium":
            self.error("wrong_reasoning", raw_path, "Expected medium reasoning")
        messages = raw.get("messages") or []
        if not isinstance(messages, list) or len(messages) < 3:
            self.error("missing_trajectory", raw_path, "Expected prompt, API response, and action evidence")
            return
        if [m.get("role") for m in messages[:2]] != ["system", "user"]:
            self.error("missing_prompts", raw_path, "Original model prompts not retained")
        counts = {"n_input_tokens": 0, "n_output_tokens": 0, "n_cache_tokens": 0}
        responses = 0
        costs = 0.0
        expected_response_model = self.expected_model.split("/", 1)[-1]
        for message in messages:
            extra = message.get("extra") or {}
            costs += extra.get("cost") or 0.0
            response = extra.get("response") or message
            if not isinstance(response, dict) or response.get("object") != "response":
                continue
            responses += 1
            returned_model = response.get("model") or ""
            if returned_model != expected_response_model and not returned_model.startswith(expected_response_model + "-"):
                self.error("wrong_response_model", raw_path, "Actual API response records another model")
            usage = response.get("usage") or {}
            if not usage:
                self.error("missing_usage", raw_path, "API response has no billed token usage")
            counts["n_input_tokens"] += usage.get("input_tokens") or 0
            counts["n_output_tokens"] += usage.get("output_tokens") or 0
            counts["n_cache_tokens"] += (usage.get("input_tokens_details") or {}).get("cached_tokens") or 0
        if not responses:
            self.error("no_api_execution", raw_path, "No actual API response retained", "infrastructure_failure")
        context = record.get("agent_result") or {}
        for field, value in counts.items():
            self.equal(context.get(field), value, prefix + "result.agent_result." + field)
        recorded_cost = context.get("cost_usd")
        if recorded_cost is None or abs(recorded_cost - costs) > 1e-6:
            self.error("cost_mismatch", raw_path, "Harbor cost and saved response costs differ")
        if responses and costs <= 0:
            self.error("untracked_cost", raw_path, "Nonzero API usage requires nonzero cost accounting")
        exit_status = info.get("exit_status")
        bounded_timeout = (record.get("exception_info") or {}).get("exception_type") == "AgentTimeoutError"
        if exit_status not in {"Submitted", "LimitsExceeded", "TimeExceeded", "RepeatedFormatError"} and not bounded_timeout:
            self.error("agent_exit", raw_path, f"Agent did not finish a valid bounded attempt: {exit_status}", "infrastructure_failure")
        self.file(prefix + "agent/trajectory.json", nonempty=True)

    def aggregate(self, evals: dict, records: dict, exceptions: dict):
        recorded = {}
        recorded_exceptions = {}
        n_trials = n_errors = 0
        for key, data in evals.items():
            n_trials += data.get("n_trials", 0)
            n_errors += data.get("n_errors", 0)
            for reward, trials in data.get("reward_stats", {}).get("reward", {}).items():
                try:
                    reward_value = float(reward)
                except (ValueError, TypeError):
                    self.error("aggregate_reward", "result.stats.evals", "Invalid reward bucket")
                    continue
                for trial in trials:
                    if trial in recorded:
                        self.error("duplicate_aggregate_trial", "result.stats.evals", trial)
                    recorded[trial] = reward_value
            for exception, trials in data.get("exception_stats", {}).items():
                for trial in trials:
                    if trial in recorded_exceptions:
                        self.error("duplicate_aggregate_exception", "result.stats.evals", trial)
                    recorded_exceptions[trial] = exception
        expected = {name: data["reward"] for name, data in records.items()}
        if recorded != expected:
            self.error("aggregate_mismatch", "result.stats.evals", "Reward buckets do not match actual retained trial results")
        if recorded_exceptions != exceptions:
            self.error("exception_aggregate_mismatch", "result.stats.evals", "Exception buckets do not match retained results")
        self.equal(n_trials, len(records), "result.stats.evals.n_trials")
        self.equal(n_errors, len(exceptions), "result.stats.evals.n_errors")

    def archive(self, path: Path) -> bool:
        before = len(self.errors)
        try:
            if path.resolve().is_relative_to(self.job):
                raise ValueError("Archive must be outside the original job directory")
            files = {}
            for item in self.job.rglob("*"):
                if item.is_symlink():
                    raise ValueError("Job contains a symlink")
                if item.is_file():
                    files[item.relative_to(self.job).as_posix()] = item
            with zipfile.ZipFile(path) as archive:
                entries = {}
                for info in archive.infolist():
                    name = info.filename
                    parts = PurePosixPath(name).parts
                    if name.startswith("/") or ".." in parts or "\\" in name or not parts:
                        raise ValueError("Archive has unsafe paths")
                    if stat.S_ISLNK(info.external_attr >> 16):
                        raise ValueError("Archive contains a symlink")
                    if info.is_dir():
                        continue
                    normalized = PurePosixPath(name).as_posix()
                    if normalized in entries:
                        raise ValueError("Archive contains duplicate paths")
                    entries[normalized] = info
                if set(entries) != set(files):
                    self.error("archive_members", str(path),
                               f"ZIP must contain job files at root; missing={len(set(files) - set(entries))}, extra={len(set(entries) - set(files))}")
                for name in set(entries) & set(files):
                    with archive.open(entries[name]) as stream:
                        hashed = hashlib.file_digest(stream, "sha256").hexdigest()
                    if hashed != digest_file(files[name]):
                        self.error("archive_bytes", name, "Archive differs from original retained job")
        except (OSError, ValueError, RuntimeError, zipfile.BadZipFile) as exc:
            self.error("archive", str(path), str(exc))
        return len(self.errors) == before

    def report(self, languages, records, exceptions, job_valid, archive_valid):
        if job_valid:
            status = "invalid_submission" if archive_valid is False else ("valid_submission" if archive_valid else "valid_job")
        elif self.job_finished is False:
            status = "unfinished"
        elif any(e["kind"] == "infrastructure_failure" for e in self.errors):
            status = "infrastructure_failure"
        elif any(e["kind"] == "unfinished" for e in self.errors):
            status = "unfinished"
        else:
            status = "invalid"
        score = None
        by_language = {}
        if job_valid:
            resolved = sum(r["reward"] for r in records.values())
            score = dict(resolved=resolved, total=49, pass_at_1=resolved / 49)
            for language, total in EXPECTED_COUNTS.items():
                solved = sum(r["reward"] for r in records.values() if languages.get(r["task"]) == language)
                by_language[language] = dict(resolved=solved, total=total, pass_at_1=solved / total)
        return dict(status=status, valid=job_valid and archive_valid is not False,
                    job_valid=job_valid, archive_valid=archive_valid, job=str(self.job),
                    expected_trials=49, observed_reward_trials=len(records),
                    expected_model=self.expected_model, score=score, by_language=by_language,
                    trajectory=dict(kind="native_mini_swe_agent_api_responses_and_atif", api_usage_captured=True),
                    exceptions=exceptions, errors=self.errors, warnings=self.warnings,
                    limitations=["Checks retained metadata and file consistency, not cryptographic authenticity or patch semantics.",
                                 "Provider billing is authoritative; retained costs are LiteLLM estimates from saved usage and price metadata.",
                                 "Does not inspect evaluator logs/tests or infer infrastructure failure from a numeric zero alone.",
                                 "Local task digests are retained and cross-checked between locks, not recomputed from benchmark files."])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job", type=Path, help="Original timestamped Harbor job directory")
    parser.add_argument("--zip", type=Path, dest="archive", help="Optional ZIP to compare byte-for-byte with job")
    parser.add_argument("--dataset", type=Path, default=DEFAULT_DATASET)
    parser.add_argument("--expected-model", default="openai/gpt-6-luna")
    args = parser.parse_args()
    validator = Validator(args.job, args.dataset, args.expected_model)
    try:
        report = validator.validate(args.archive)
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        validator.error("malformed_run", str(args.job), f"{type(exc).__name__}: {exc}")
        report = validator.report({}, {}, {}, False, None)
    print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))
    return 0 if report["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
