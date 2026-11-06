"""Shared host-side chat-completions engine for the SWE-MERA custom agents.

The agents built on this module run inside Harbor's host process: model
requests go directly from the host to the configured OpenAI-compatible
endpoint, while every tool command is executed by Harbor inside the task
environment. Nothing is installed in the (network-restricted) task container,
which is what makes these agents usable as Stage 2 submissions.

Subclasses provide the prompts, the tool schemas, and the tool dispatch; this
module provides the conversation loop, retry/compaction handling, format-error
recovery, submission detection, usage accounting, and trajectory persistence.
"""

from __future__ import annotations

import asyncio
import json
import time
from datetime import datetime, timezone
from typing import Any, override

import httpx

from harbor.agents.base import BaseAgent
from harbor.agents.model_connection import ModelConnectionSpec
from harbor.environments.base import BaseEnvironment
from harbor.models.agent.context import AgentContext


# Environment variables mini-swe-agent sets for every executed command. They
# keep pager and progress-bar output out of the model's context.
COMMAND_ENV = {
    "PAGER": "cat",
    "MANPAGER": "cat",
    "LESS": "-R",
    "PIP_PROGRESS_BAR": "off",
    "TQDM_DISABLE": "1",
}

DEFAULT_SUBMIT_TOKEN = "COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT"


def _parse_bool(value: bool | str, name: str) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, str) and value.strip().lower() in {"true", "1", "yes", "on"}:
        return True
    if isinstance(value, str) and value.strip().lower() in {"false", "0", "no", "off"}:
        return False
    raise ValueError(f"{name} must be a boolean, got {value!r}")


def _positive_int(value: int | str, name: str) -> int:
    try:
        parsed = int(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be an integer") from exc
    if parsed <= 0:
        raise ValueError(f"{name} must be greater than zero")
    return parsed


def _non_negative_int(value: int | str, name: str) -> int:
    try:
        parsed = int(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be an integer") from exc
    if parsed < 0:
        raise ValueError(f"{name} must not be negative")
    return parsed


def _truncate(text: str | None, limit: int) -> str:
    value = text or ""
    if len(value) <= limit:
        return value
    head = limit // 2
    tail = limit - head
    omitted = len(value) - limit
    return f"{value[:head]}\n... [{omitted} characters omitted] ...\n{value[-tail:]}"


# Public alias for sibling modules in this package.
truncate_text = _truncate


class HostChatAgent(BaseAgent):
    """Chat-completions agent loop executed in Harbor's host process.

    The loop follows the mini-swe-agent control flow: query the model, parse
    tool calls (an invalid or missing call produces a format-error user
    message and the malformed assistant message is never sent back), execute
    the actions, append observation messages, and finish when a command
    reports the submission token or a limit is exceeded.
    """

    MODEL_CONNECTION = ModelConnectionSpec(
        api_key_envs=("REACT_AGENT_API_KEY", "OPENAI_API_KEY"),
        base_url_envs=(
            "REACT_AGENT_BASE_URL",
            "OPENAI_BASE_URL",
            "OPENAI_API_BASE",
        ),
        passthrough=True,
    )

    # --- subclass configuration -------------------------------------------
    tools: list[dict[str, Any]] = []
    trajectory_filename = "host-agent-trajectory.json"
    agent_kind = "host-chat-agent"

    def __init__(
        self,
        max_steps: int | str = 100,
        max_tokens: int | str = 4096,
        command_timeout_sec: int | str = 600,
        request_timeout_sec: int | str = 600,
        max_request_attempts: int | str = 4,
        max_consecutive_format_errors: int | str = 3,
        max_tool_output_chars: int | str = 20000,
        keep_full_tool_outputs: int | str = 6,
        max_history_steps: int | str = 0,
        max_request_tokens: int | str = 96000,
        compact_history: bool | str = True,
        temperature: float | str | None = None,
        workdir: str = "/testbed",
        submit_token: str = DEFAULT_SUBMIT_TOKEN,
        wall_time_limit_sec: int | str = 1560,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        super().__init__(*args, **kwargs)
        self.max_steps = _positive_int(max_steps, "max_steps")
        # 0 means "let the server choose" (no max_tokens sent).
        self.max_tokens = _non_negative_int(max_tokens, "max_tokens")
        # 0 disables the wall-clock guard. The default stops the agent after
        # 26 minutes so the verifier keeps headroom inside the evaluator's
        # 30-minutes-per-task budget; Harbor's own agent timeout still bounds
        # the run regardless.
        self.wall_time_limit_sec = _non_negative_int(
            wall_time_limit_sec, "wall_time_limit_sec"
        )
        self.command_timeout_sec = _positive_int(
            command_timeout_sec, "command_timeout_sec"
        )
        self.request_timeout_sec = _positive_int(
            request_timeout_sec, "request_timeout_sec"
        )
        self.max_request_attempts = _positive_int(
            max_request_attempts, "max_request_attempts"
        )
        self.max_consecutive_format_errors = _positive_int(
            max_consecutive_format_errors, "max_consecutive_format_errors"
        )
        self.max_tool_output_chars = _positive_int(
            max_tool_output_chars, "max_tool_output_chars"
        )
        self.keep_full_tool_outputs = _positive_int(
            keep_full_tool_outputs, "keep_full_tool_outputs"
        )
        # 0 keeps the whole conversation regardless of length; a positive
        # value caps the number of assistant steps sent (rarely needed —
        # the token budget below is the primary bound).
        self.max_history_steps = _non_negative_int(
            max_history_steps, "max_history_steps"
        )
        # Approximate prompt-token budget for one request (chars/3.5). The
        # conversation is sent verbatim while it fits; past the budget the
        # oldest tool outputs are shortened first, then oldest steps dropped.
        # The default leaves room for max_tokens output and template overhead
        # inside the submission server's --max-model-len 131072. 0 disables it.
        self.max_request_tokens = _non_negative_int(
            max_request_tokens, "max_request_tokens"
        )
        self.compact_history = _parse_bool(compact_history, "compact_history")
        if temperature is None or (
            isinstance(temperature, str) and temperature.strip() == ""
        ):
            self.temperature: float | None = None
        else:
            self.temperature = float(temperature)
        self.workdir = workdir
        self.submit_token = submit_token

        self.environment: BaseEnvironment | None = None
        # Conversation state for the current run().
        self._messages: list[dict[str, Any]] = []
        self._steps: list[dict[str, Any]] = []
        self._usage = {"prompt_tokens": 0, "completion_tokens": 0, "cached_tokens": 0}
        # Start from the configured bounds; a server-side context-length
        # rejection can only tighten them further via _compact_more().
        self._history_limit = self.max_history_steps
        self._char_budget = (
            self.max_request_tokens * self._CHARS_PER_TOKEN
            if self.max_request_tokens
            else None
        )
        self._started_at: float | None = None

    def _elapsed_sec(self) -> float:
        if self._started_at is None:
            return 0.0
        return time.monotonic() - self._started_at

    def _remaining_wall_sec(self) -> int | None:
        """Seconds of agent wall-time budget left, or None when unbounded."""
        if not self.wall_time_limit_sec:
            return None
        return max(
            0, int(self.wall_time_limit_sec - self._elapsed_sec())
        )

    def _clamp_command_timeout(self, timeout_sec: int) -> int:
        """Keep a command inside the remaining wall-time budget."""
        remaining = self._remaining_wall_sec()
        if remaining is None:
            return timeout_sec
        return max(30, min(timeout_sec, remaining))

    # --- Harbor API --------------------------------------------------------

    @override
    async def setup(self, environment: BaseEnvironment) -> None:
        # Nothing to install: this agent runs in Harbor's host process and
        # uses only dependencies already pinned by the runner environment.
        return None

    def _api_model_name(self) -> str:
        if not self.model_name:
            raise ValueError("A model must be supplied with --model")
        if "/" in self.model_name:
            return self.model_name.split("/", 1)[1]
        return self.model_name

    # --- hooks --------------------------------------------------------------

    def initial_messages(self, instruction: str) -> list[dict[str, Any]]:
        """Return the [system, first user] messages for a task."""
        raise NotImplementedError

    def format_error_message(self, error: str, finish_reason: str | None) -> str:
        """User-message shown when a model response has no usable tool call."""
        raise NotImplementedError

    async def execute_tool(
        self, name: str, arguments: dict[str, Any], tool_call_id: str
    ) -> tuple[str, bool]:
        """Execute one tool call; return (observation text, submitted?)."""
        raise NotImplementedError

    def validate_tool_calls(
        self, tool_calls: list[dict[str, Any]]
    ) -> str | None:
        """Return an error string when the calls cannot be executed."""
        return None

    # --- message preparation -------------------------------------------------

    # Rough conversion for the request-size estimate below.
    _CHARS_PER_TOKEN = 3.5

    def _request_chars(self, messages: list[dict[str, Any]]) -> int:
        return sum(
            len(str(m.get("content") or ""))
            + len(str(m.get("reasoning_content") or ""))
            + 96  # role/id/tool_call overhead per message
            for m in messages
        )

    @staticmethod
    def _truncate_old_tool_outputs(
        messages: list[dict[str, Any]], keep_full: int
    ) -> list[dict[str, Any]]:
        """Shorten all but the last ``keep_full`` tool outputs to 800 chars."""
        tool_indexes = [i for i, m in enumerate(messages) if m.get("role") == "tool"]
        old_indexes = tool_indexes[:-keep_full] if keep_full > 0 else tool_indexes
        for index in old_indexes:
            messages[index] = dict(messages[index])
            messages[index]["content"] = _truncate(
                str(messages[index].get("content") or ""), 800
            )
        return messages

    def _request_messages(
        self, messages: list[dict[str, Any]]
    ) -> list[dict[str, Any]]:
        """Return the conversation to send, kept verbatim while it fits.

        The full history is preserved unless the assembled request would
        exceed the context budget (``max_request_tokens``; the submission
        server runs ``--max-model-len 131072``). Past the budget, degradation is
        gradual: old tool outputs are shortened first, then oldest steps are
        dropped, always keeping the system message and the original task.
        """
        prefix = [dict(m) for m in messages[:2]]
        chunks: list[list[dict[str, Any]]] = []
        for message in messages[2:]:
            copied = dict(message)
            if copied.get("role") == "assistant":
                chunks.append([copied])
            elif chunks:
                chunks[-1].append(copied)
            else:
                prefix.append(copied)

        selected = chunks
        dropped = False
        if self._history_limit and self._history_limit < len(chunks):
            selected = chunks[-self._history_limit :]
            dropped = True

        def assemble() -> list[dict[str, Any]]:
            assembled = prefix[:]
            for chunk in selected:
                assembled.extend(dict(m) for m in chunk)
            return assembled

        compacted = assemble()
        truncated = False
        if self._char_budget is not None:
            if self._request_chars(compacted) > self._char_budget:
                compacted = self._truncate_old_tool_outputs(
                    compacted, self.keep_full_tool_outputs
                )
                truncated = True
            while (
                self._request_chars(compacted) > self._char_budget
                and len(selected) > 1
            ):
                selected = selected[1:]
                dropped = True
                compacted = self._truncate_old_tool_outputs(
                    assemble(), self.keep_full_tool_outputs
                )

        if dropped:
            omission_note = (
                "\n\nEarlier steps were omitted to stay within the model context "
                "limit. The filesystem already contains their effects. Inspect "
                "the current repository state and continue; do not restart the "
                "task from scratch."
            )
            prefix[0] = dict(prefix[0])
            prefix[0]["content"] = str(prefix[0].get("content") or "") + omission_note
            compacted = assemble()
            if truncated:
                compacted = self._truncate_old_tool_outputs(
                    compacted, self.keep_full_tool_outputs
                )

        for message in compacted:
            if message.get("role") != "assistant":
                continue
            if message.get("content") is not None:
                message["content"] = _truncate(str(message["content"]), 2000)
            for key in ("reasoning_content", "reasoning"):
                if message.get(key) is not None:
                    message[key] = _truncate(str(message[key]), 3000)
        return compacted

    def _compact_more(self) -> bool:
        """Backstop when the server rejects the request for context length.

        The budget estimate above is conservative; if the server still
        refuses, halve the request budget (or the step limit, when no token
        budget is configured) and retry. Returns False once exhausted.
        """
        if not self.compact_history:
            return False
        floor = 8_000
        if self._char_budget is not None:
            if self._char_budget <= floor:
                return False
            self._char_budget = max(floor, self._char_budget / 2)
            self.logger.info(
                "Context limit hit; request budget reduced to %d chars",
                int(self._char_budget),
            )
            return True
        if self._history_limit and self._history_limit > 1:
            self._history_limit = max(1, self._history_limit // 2)
            self.logger.info(
                "Context limit hit; keeping last %d steps", self._history_limit
            )
            return True
        if not self._history_limit and self._assistant_steps() > 1:
            self._history_limit = max(1, self._assistant_steps() // 2)
            self.logger.info(
                "Context limit hit; keeping last %d steps", self._history_limit
            )
            return True
        return False

    def _assistant_steps(self) -> int:
        return sum(1 for m in self._messages if m.get("role") == "assistant")

    # --- model requests ------------------------------------------------------

    def _chat_payload(self, messages: list[dict[str, Any]]) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "model": self._api_model_name(),
            "messages": self._request_messages(messages),
            "tools": self.tools,
            "tool_choice": "auto",
        }
        if self.max_tokens > 0:
            payload["max_tokens"] = self.max_tokens
        if self.temperature is not None:
            payload["temperature"] = self.temperature
        return payload

    async def _chat_completion(
        self,
        client: httpx.AsyncClient,
        endpoint: str,
        api_key: str,
    ) -> dict[str, Any]:
        last_error: Exception | None = None
        for attempt in range(1, self.max_request_attempts + 1):
            payload = self._chat_payload(self._messages)
            try:
                response = await client.post(
                    endpoint,
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json",
                        **(
                            {"X-Session-ID": self.session_id}
                            if self.session_id
                            else {}
                        ),
                    },
                    json=payload,
                )
                if response.status_code < 400:
                    return response.json()
                detail = _truncate(response.text, 4000)
                body = response.text.lower()
                context_too_long = response.status_code == 400 and (
                    "maximum context length" in body
                    or "context length" in body
                    or "context_length_exceeded" in body
                )
                if context_too_long and self._compact_more():
                    last_error = RuntimeError(
                        f"LLM returned HTTP {response.status_code}: {detail}"
                    )
                    continue
                error = RuntimeError(
                    f"LLM returned HTTP {response.status_code}: {detail}"
                )
                if (
                    response.status_code not in {408, 409, 429}
                    and not 500 <= response.status_code < 600
                ):
                    raise error
                last_error = error
            except (httpx.TimeoutException, httpx.NetworkError) as exc:
                last_error = exc
            if attempt < self.max_request_attempts:
                await asyncio.sleep(2 ** (attempt - 1))
        raise RuntimeError(
            f"LLM request failed after {self.max_request_attempts} attempts: "
            f"{last_error}"
        )

    # --- tool call handling ----------------------------------------------------

    @staticmethod
    def _normalize_tool_calls(
        raw_tool_calls: list[dict[str, Any]] | None,
    ) -> list[dict[str, Any]]:
        calls: list[dict[str, Any]] = []
        for index, call in enumerate(raw_tool_calls or []):
            function = call.get("function") or {}
            raw_arguments = function.get("arguments")
            if isinstance(raw_arguments, str):
                try:
                    arguments = json.loads(raw_arguments)
                except (json.JSONDecodeError, TypeError):
                    arguments = None
            else:
                arguments = raw_arguments
            if not isinstance(arguments, dict):
                arguments = None
            calls.append(
                {
                    "id": str(call.get("id") or f"call_{index + 1}"),
                    "name": str(function.get("name") or ""),
                    "arguments": arguments,
                    "raw_arguments": raw_arguments,
                }
            )
        return calls

    def _output_reports_submission(self, output: str, return_code: int) -> bool:
        lines = (output or "").lstrip().splitlines()
        return (
            bool(lines)
            and lines[0].strip() == self.submit_token
            and return_code == 0
        )

    # --- trajectory -------------------------------------------------------------

    def _trajectory_path(self):
        return self.logs_dir / self.trajectory_filename

    def _save_trajectory(self, trajectory: dict[str, Any]) -> None:
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        target = self._trajectory_path()
        temporary = target.with_suffix(".json.tmp")
        temporary.write_text(
            json.dumps(trajectory, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        temporary.replace(target)

    def _base_trajectory(self, instruction: str) -> dict[str, Any]:
        return {
            "agent": self.name(),
            "agent_kind": self.agent_kind,
            "version": self.version(),
            "model": self._api_model_name(),
            "endpoint": (self.model_connection.base_url or ""),
            "started_at": _utc_now(),
            "task": instruction,
            "messages": [],
            "steps": [],
            "usage": dict(self._usage),
            "stop_reason": None,
            "exit_status": None,
            "submission": "",
        }

    # --- main loop -----------------------------------------------------------------

    @override
    async def run(
        self,
        instruction: str,
        environment: BaseEnvironment,
        context: AgentContext,
    ) -> None:
        access = self.model_connection
        if not access.base_url:
            raise ValueError(
                "No model endpoint configured. Set REACT_AGENT_BASE_URL or "
                "OPENAI_BASE_URL."
            )
        if not access.api_key:
            raise ValueError(
                "No API key configured. Set REACT_AGENT_API_KEY or OPENAI_API_KEY "
                "(use 'dummy' for a local vLLM server)."
            )
        endpoint = f"{access.base_url.rstrip('/')}/chat/completions"

        self.environment = environment
        self._started_at = time.monotonic()
        self._messages = self.initial_messages(instruction)
        self._steps = []
        self._usage = {"prompt_tokens": 0, "completion_tokens": 0, "cached_tokens": 0}
        self._history_limit = self.max_history_steps
        self._char_budget = (
            self.max_request_tokens * self._CHARS_PER_TOKEN
            if self.max_request_tokens
            else None
        )

        trajectory = self._base_trajectory(instruction)
        trajectory["messages"] = [dict(m) for m in self._messages]

        consecutive_format_errors = 0
        submission = ""
        exit_status = "LimitsExceeded"
        timeout = httpx.Timeout(float(self.request_timeout_sec), connect=30.0)

        try:
            async with httpx.AsyncClient(timeout=timeout) as client:
                step_number = 0
                while step_number < self.max_steps:
                    remaining = self._remaining_wall_sec()
                    if remaining is not None and remaining <= 0:
                        exit_status = "TimeExceeded"
                        trajectory["stop_reason"] = "wall_time_limit"
                        break
                    step_number += 1
                    response = await self._chat_completion(client, endpoint, access.api_key)
                    self._record_usage(response)

                    choices = response.get("choices") or []
                    if not choices:
                        raise RuntimeError("LLM response contains no choices")
                    choice = choices[0]
                    raw_message = choice.get("message") or {}
                    finish_reason = choice.get("finish_reason")

                    tool_calls = self._normalize_tool_calls(
                        raw_message.get("tool_calls")
                    )
                    validation_error = self.validate_tool_calls(tool_calls)

                    step_record: dict[str, Any] = {
                        "step": step_number,
                        "timestamp": _utc_now(),
                        "finish_reason": finish_reason,
                        "assistant": _jsonable_message(raw_message),
                        "tool_results": [],
                    }
                    self._steps.append(step_record)

                    if not tool_calls or validation_error:
                        error = validation_error or (
                            "No tool calls found in the response. Every response "
                            "MUST include at least one tool call."
                        )
                        correction = {
                            "role": "user",
                            "content": self.format_error_message(
                                error, finish_reason
                            ),
                        }
                        self._messages.append(correction)
                        step_record["format_error"] = error
                        trajectory["messages"] = [dict(m) for m in self._messages]
                        self._save_trajectory(trajectory)
                        consecutive_format_errors += 1
                        if (
                            0
                            < self.max_consecutive_format_errors
                            <= consecutive_format_errors
                        ):
                            exit_status = "RepeatedFormatError"
                            trajectory["stop_reason"] = "repeated_format_error"
                            break
                        continue

                    consecutive_format_errors = 0
                    assistant_message: dict[str, Any] = {
                        "role": "assistant",
                        "content": raw_message.get("content"),
                    }
                    if raw_message.get("tool_calls"):
                        assistant_message["tool_calls"] = raw_message.get("tool_calls")
                    reasoning = raw_message.get("reasoning_content") or raw_message.get(
                        "reasoning"
                    )
                    if reasoning:
                        # vLLM returns reasoning as `reasoning` and reads the
                        # normalized `reasoning_content` field on the next
                        # request; without the passthrough the model loses its
                        # plan after every tool call.
                        assistant_message["reasoning_content"] = reasoning
                    self._messages.append(assistant_message)

                    submitted = False
                    for call in tool_calls:
                        try:
                            content, call_submitted = await self.execute_tool(
                                call["name"], call["arguments"] or {}, call["id"]
                            )
                        except Exception as exc:  # tool bug must not kill the trial
                            content = (
                                f"Tool execution error: {type(exc).__name__}: {exc}"
                            )
                            call_submitted = False
                        tool_message = {
                            "role": "tool",
                            "tool_call_id": call["id"],
                            "name": call["name"] or "unknown",
                            "content": content,
                        }
                        self._messages.append(tool_message)
                        step_record["tool_results"].append(
                            {
                                "tool": call["name"],
                                "arguments": call["arguments"],
                                "output": _truncate(content, 4000),
                            }
                        )
                        submitted = submitted or call_submitted

                    trajectory["messages"] = [dict(m) for m in self._messages]
                    self._save_trajectory(trajectory)
                    if submitted:
                        submission = str(raw_message.get("content") or reasoning or "")
                        exit_status = "Submitted"
                        trajectory["stop_reason"] = "submitted"
                        break
                else:
                    trajectory["stop_reason"] = "max_steps"
        except Exception as exc:
            trajectory["stop_reason"] = "error"
            trajectory["error"] = f"{type(exc).__name__}: {exc}"
            raise
        finally:
            trajectory["finished_at"] = _utc_now()
            trajectory["exit_status"] = exit_status
            trajectory["submission"] = _truncate(submission, 4000)
            trajectory["steps"] = self._steps
            trajectory["usage"] = dict(self._usage)
            self._save_trajectory(trajectory)
            context.n_input_tokens = self._usage["prompt_tokens"]
            context.n_output_tokens = self._usage["completion_tokens"]
            context.n_cache_tokens = self._usage["cached_tokens"]
            context.cost_usd = 0.0
            context.metadata = {
                "agent_kind": self.agent_kind,
                "steps": len(self._steps),
                "stop_reason": trajectory["stop_reason"],
                "exit_status": exit_status,
                "submission": _truncate(submission, 4000),
            }

    def _record_usage(self, response: dict[str, Any]) -> None:
        usage = response.get("usage") or {}
        details = usage.get("prompt_tokens_details") or {}
        self._usage["prompt_tokens"] += int(usage.get("prompt_tokens") or 0)
        self._usage["completion_tokens"] += int(usage.get("completion_tokens") or 0)
        self._usage["cached_tokens"] += int(details.get("cached_tokens") or 0)


def _jsonable_message(message: dict[str, Any]) -> dict[str, Any]:
    """Copy a wire message into a JSON-safe trajectory record."""
    copied = dict(message)
    content = copied.get("content")
    if isinstance(content, list):
        copied["content"] = "\n".join(
            part.get("text", str(part))
            for part in content
            if isinstance(part, dict)
        )
    for key in ("reasoning_content", "reasoning"):
        if copied.get(key) is not None:
            copied[key] = _truncate(str(copied[key]), 3000)
    return copied


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()
