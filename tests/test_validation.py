"""Synthetic infrastructure fixtures only; never loads benchmark tasks/tests."""

import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from uuid import uuid4
import zipfile


from mera_swe import validation as MODULE


class SubmissionValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.job = self.root / "original-job"
        self.job.mkdir()
        self.dataset = self.root / "dataset.toml"
        self.names = [f"{prefix}-{n:03d}" for prefix, count in (("go", 18), ("py", 16), ("php", 15))
                      for n in range(1, count + 1)]
        self.dataset.write_text("\n".join(f'[[tasks]]\nname = "swemera/{name}"\ndigest = "sha256:{"a" * 64}"'
                                          for name in self.names))
        self.job_id = str(uuid4())
        self.agent = dict(name="mini-swe-agent", model_name="openai/gpt-6-luna")
        self.timing = dict(started_at="2026-10-03T12:00:00", finished_at="2026-10-03T12:00:10")
        locks, trials = [], []
        for name in self.names:
            trial = name + "__abcdefg"
            trials.append(trial)
            task = {"path": "/unused/public/tasks/" + name}
            config = dict(task=task, trial_name=trial, job_id=self.job_id, agent=self.agent)
            lock = dict(task=dict(name=name, type="local", path=task["path"], digest="sha256:" + "a" * 64),
                        agent=self.agent, verifier={"disable": False}, environment={"type": "docker"})
            locks.append(lock)
            self.write(trial + "/config.json", config)
            self.write(trial + "/lock.json", lock)
            result = dict(id=str(uuid4()), task_name="swemera/" + name, trial_name=trial,
                          config=config, agent_info=dict(name="mini-swe-agent", version="2.4.6", model_info={"name": "gpt-6-luna", "provider":"openai"}),
                          agent_result={"n_input_tokens":100, "n_output_tokens":10, "n_cache_tokens":20, "cost_usd":0.00003},
                          verifier_result={"rewards": {"reward": 0}}, exception_info=None,
                          agent_execution=self.timing, verifier=self.timing, **self.timing)
            self.write(trial + "/result.json", result)
            self.write(trial + "/artifacts/manifest.json", [dict(source="/logs/artifacts", destination="artifacts/logs/artifacts", status="ok", type="directory")])
            self.write_text(trial + "/verifier/reward.txt", "0\n")
            self.write_text(trial + "/" + MODULE.PATCH, "")
            raw = {"info": {"mini_version":"2.4.6", "exit_status":"Submitted", "model_stats":{"instance_cost":0.00003}, "config":{"model_type":"minisweagent.models.litellm_response_model.LitellmResponseModel", "model":{"model_name":"openai/gpt-6-luna", "model_kwargs":{"reasoning":{"effort":"medium"}}}}}, "messages":[{"role":"system","content":"Synthetic prompt"},{"role":"user","content":"Synthetic issue"},{"object":"response","model":"gpt-6-luna","usage":{"input_tokens":100,"output_tokens":10,"input_tokens_details":{"cached_tokens":20}},"extra":{"cost":0.00003}}]}
            self.write(trial + "/agent/mini-swe-agent.trajectory.json", raw)
            self.write(trial + "/agent/trajectory.json", {"steps":[{"step_id":1}]})
            self.write_text(trial + "/trial.log", "Synthetic fixture, not benchmark execution.\n")
        self.trial = trials[0]
        self.write("config.json", dict(agents=[self.agent], datasets=[{"path": "/unused/public/tasks"}]))
        self.write("lock.json", dict(harbor={"version": "0.22.0"}, retry={"max_retries": 0}, trials=locks))
        self.write("result.json", dict(id=self.job_id, n_total_trials=49, **self.timing,
                   stats=dict(n_completed_trials=49, n_errored_trials=0, n_running_trials=0, n_pending_trials=0,
                              n_cancelled_trials=0, n_retries=0, evals={"synthetic": dict(n_trials=49, n_errors=0,
                              reward_stats={"reward": {"0.0": trials}}, exception_stats={})})))
        self.write_text("job.log", "Synthetic fixture, not benchmark execution.\n")

    def tearDown(self):
        self.temp.cleanup()

    def write(self, relative, data):
        self.write_text(relative, json.dumps(data))

    def write_text(self, relative, text):
        path = self.job / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def change(self, relative, callback):
        data = json.loads((self.job / relative).read_text())
        callback(data)
        self.write(relative, data)

    def validate(self, archive=None):
        return MODULE.Validator(self.job, self.dataset, "openai/gpt-6-luna").validate(archive)

    def archive(self, prefix=""):
        path = self.root / "submission.zip"
        with zipfile.ZipFile(path, "w") as archive:
            for file in self.job.rglob("*"):
                if file.is_file():
                    archive.write(file, prefix + file.relative_to(self.job).as_posix())
        return path

    def test_all_actual_zero_rewards_and_empty_patches_are_valid(self):
        report = self.validate()
        self.assertTrue(report["job_valid"], report["errors"])
        self.assertEqual(report["score"], dict(resolved=0, total=49, pass_at_1=0))
        self.assertEqual(report["by_language"]["Go"]["total"], 18)
        self.assertIsNone(report["archive_valid"])

    def test_unfinished_is_not_reported_as_zero(self):
        self.change("result.json", lambda obj: obj.update(finished_at=None))
        report = self.validate()
        self.assertEqual(report["status"], "unfinished")
        self.assertIsNone(report["score"])

    def test_missing_reward_is_infrastructure_failure(self):
        self.change(self.trial + "/result.json", lambda obj: obj.update(verifier_result=None))
        report = self.validate()
        self.assertEqual(report["status"], "infrastructure_failure")
        self.assertIsNone(report["score"])

    def test_running_job_with_missing_trial_reward_is_unfinished(self):
        self.change("result.json", lambda obj: obj.update(finished_at=None))
        self.change(self.trial + "/result.json", lambda obj: obj.update(verifier_result=None))
        self.assertEqual(self.validate()["status"], "unfinished")

    def test_reward_boolean_is_not_a_numeric_zero(self):
        self.change(self.trial + "/result.json", lambda obj: obj.update(verifier_result={"rewards": {"reward": False}}))
        self.assertFalse(self.validate()["job_valid"])

    def test_infrastructure_exception_with_reward_still_fails(self):
        self.change(self.trial + "/result.json", lambda obj: obj.update(exception_info={"exception_type": "VerifierTimeoutError"}))
        report = self.validate()
        self.assertEqual(report["status"], "infrastructure_failure")

    def test_agent_timeout_with_completed_verifier_keeps_actual_reward(self):
        self.change(self.trial + "/result.json", lambda obj: obj.update(exception_info={"exception_type": "AgentTimeoutError"}))
        def modify(obj):
            obj["stats"]["n_errored_trials"] = 1
            obj["stats"]["evals"]["synthetic"]["n_errors"] = 1
            obj["stats"]["evals"]["synthetic"]["exception_stats"] = {"AgentTimeoutError": [self.trial]}
        self.change("result.json", modify)
        report = self.validate()
        self.assertTrue(report["job_valid"], report["errors"])
        self.assertEqual(report["warnings"][0]["code"], "agent_timeout")

    def test_duplicate_trial_rejected(self):
        self.change(self.names[1] + "__abcdefg/result.json", lambda obj: obj.update(task_name="swemera/" + self.names[0]))
        self.assertIn("task_set", {e["code"] for e in self.validate()["errors"]})

    def test_no_retries_or_extra_attempts(self):
        for field, value in (("n_attempts", 2), ("retry", {"max_retries": 1})):
            with self.subTest(field=field):
                self.change("config.json", lambda obj: obj.update({field: value}))
                self.assertFalse(self.validate()["job_valid"])
                self.change("config.json", lambda obj: obj.pop(field))

    def test_missing_trajectory_and_patch_rejected(self):
        (self.job / self.trial / MODULE.PATCH).unlink()
        (self.job / self.trial / "agent/mini-swe-agent.trajectory.json").unlink()
        report = self.validate()
        self.assertFalse(report["job_valid"])
        self.assertIsNone(report["score"])

    def test_aggregate_cannot_override_actual_trial_reward(self):
        self.change("result.json", lambda obj: obj["stats"]["evals"]["synthetic"]["reward_stats"]["reward"].update({"1": [self.trial]}))
        self.assertIn("aggregate_mismatch", {e["code"] for e in self.validate()["errors"]})

    def test_wrong_model_or_runner_rejected(self):
        self.change("lock.json", lambda obj: obj["harbor"].update(version="0.23.0"))
        self.change(self.trial + "/result.json", lambda obj: obj["agent_info"]["model_info"].update(name="other-model"))
        self.assertFalse(self.validate()["job_valid"])

    def test_wrong_actual_api_model_rejected(self):
        self.change(self.trial + "/agent/mini-swe-agent.trajectory.json", lambda obj: obj["messages"][2].update(model="gpt-other"))
        self.assertIn("wrong_response_model", {e["code"] for e in self.validate()["errors"]})

    def test_billing_usage_mismatch_rejected(self):
        self.change(self.trial + "/result.json", lambda obj: obj["agent_result"].update(n_input_tokens=99))
        self.assertFalse(self.validate()["job_valid"])

    def test_auth_failure_is_not_model_failure(self):
        self.change(self.trial + "/agent/mini-swe-agent.trajectory.json", lambda obj: obj["info"].update(exit_status="AuthenticationError"))
        self.assertEqual(self.validate()["status"], "infrastructure_failure")

    def test_cost_limit_is_a_valid_bounded_attempt(self):
        self.change(self.trial + "/agent/mini-swe-agent.trajectory.json", lambda obj: obj["info"].update(exit_status="LimitsExceeded"))
        self.assertTrue(self.validate()["job_valid"])

    def test_embedded_regrade_or_disabled_verifier_rejected(self):
        def modify(obj):
            obj["config"]["verifier"] = {"disable": True}
            obj["config"]["source_trial"] = {"action": "regrade"}
        self.change(self.trial + "/result.json", modify)
        codes = {e["code"] for e in self.validate()["errors"]}
        self.assertIn("not_original_run", codes)
        self.assertIn("verification_disabled", codes)

    def test_oracle_agent_info_rejected(self):
        self.change(self.trial + "/result.json", lambda obj: obj["agent_info"].update(name="oracle"))
        self.assertIn("wrong_agent", {e["code"] for e in self.validate()["errors"]})

    def test_embedded_trial_cannot_escape_job(self):
        self.change("result.json", lambda obj: obj.update(trial_results=[{"task_name": "go-001", "trial_name": "../outside"}]))
        self.assertIn("unknown_embedded_trial", {e["code"] for e in self.validate()["errors"]})
        validator = MODULE.Validator(self.job, self.dataset, "openai/gpt-6-luna")
        self.assertFalse(validator.file("../dataset.toml"))
        self.assertEqual(validator.errors[0]["code"], "outside_job")

    def test_real_harbor_models_serialize_compatible_evidence(self):
        from harbor.models.job.lock import JobLock
        from harbor.models.job.result import JobResult
        from harbor.models.trial.result import TrialResult
        raw_lock = json.loads((self.job / "lock.json").read_text())
        raw_lock["n_concurrent_trials"] = 1
        lock = JobLock.model_validate(raw_lock)
        self.write_text("lock.json", lock.model_dump_json(exclude_none=True))
        for name, trial_lock in zip(self.names, lock.trials):
            trial = name + "__abcdefg"
            self.write_text(trial + "/lock.json", trial_lock.model_dump_json(exclude_none=True))
            raw = json.loads((self.job / trial / "result.json").read_text())
            raw.update(trial_uri=(self.job / trial).as_uri(), task_id=raw["config"]["task"], task_checksum="a" * 64)
            result = TrialResult.model_validate(raw)
            self.write_text(trial + "/result.json", result.model_dump_json())
            self.write_text(trial + "/config.json", result.config.model_dump_json(exclude_defaults=True))
        job_result = JobResult.model_validate_json((self.job / "result.json").read_text())
        self.write_text("result.json", job_result.model_dump_json(exclude={"trial_results"}))
        report = self.validate()
        self.assertTrue(report["job_valid"], report["errors"])

    def test_zip_root_and_byte_equality(self):
        report = self.validate(self.archive())
        self.assertEqual(report["status"], "valid_submission", report["errors"])
        self.write_text("job.log", "Changed after packaging\n")
        report = self.validate(self.root / "submission.zip")
        self.assertEqual(report["status"], "invalid_submission")
        self.assertTrue(report["job_valid"])

    def test_wrapped_zip_rejected(self):
        report = self.validate(self.archive("wrong-wrapper/"))
        self.assertFalse(report["archive_valid"])

    def test_unsafe_zip_path_rejected(self):
        path = self.archive()
        with zipfile.ZipFile(path, "a") as archive:
            archive.writestr("../escape", "bad")
        self.assertFalse(self.validate(path)["archive_valid"])


if __name__ == "__main__":
    unittest.main()
