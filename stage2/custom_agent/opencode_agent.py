"""opencode-style coding agent executed in Harbor's host process.

This agent reimplements opencode's core tool suite for SWE-MERA Stage 2 so it
can run as ``custom_agent``: nothing is installed in the (network-restricted)
task container, model requests come from the host, and every tool operation is
performed inside the task environment through Harbor's exec API.

The tool schemas mirror opencode's built-in tools:

- ``read``   — file (line-numbered, ``<line>: <content>``) or directory
  listing, with 1-based ``offset`` and ``limit`` (capped at 2000 lines),
- ``write``  — create/overwrite a file, creating parent directories,
- ``edit``   — exact-match ``oldString`` → ``newString`` replacement, once by
  default or every occurrence with ``replaceAll``; returns a unified diff,
- ``bash``   — run a shell command in the repository,
- ``grep``   — regex/literal content search with glob filtering,
- ``glob``   — file pattern search.

File contents are transferred to and from the container as base64 so no shell
quoting issues can corrupt writes or reads.
"""

from __future__ import annotations

import base64
import difflib
import shlex
from pathlib import PurePosixPath
from typing import Any, override

from custom_agent.host_agent_base import (
    COMMAND_ENV,
    HostChatAgent,
    truncate_text,
)


SYSTEM_PROMPT = """You are opencode, an autonomous software-engineering agent.

You are connected to a remote development environment. The repository checkout
is at /testbed; all tools operate there. Solve the user's issue by inspecting
the repository, editing the implementation, and running the relevant tests.
Work directly on the repository; do not merely describe a possible solution
and do not ask the user to perform steps for you.

# Tools

- read: read a file (with 1-based line numbers) or list a directory. Prefer
  one larger read over many small slices; use grep to locate content first.
- write: create or overwrite a file with full content (parent directories are
  created automatically). Use it for new files; for partial changes use edit.
- edit: replace exact existing text (oldString) with newString. oldString must
  be unique in the file unless replaceAll is true. Always read the file first
  and copy oldString exactly, including indentation.
- bash: run a shell command in /testbed (build, test, git diff, etc.).
- grep: search file contents (regex by default, or literal).
- glob: find files by pattern (for example **/*.go).

# Working rules

- Make the smallest correct change, preserve existing conventions, and do not
  modify tests unless the task explicitly requires it.
- Avoid creating backup or temporary files in the repository.
- Directory and environment changes do not persist between bash calls; prefix
  commands with `cd /testbed && ...` when needed.
- Reason briefly before each tool call. Do not repeat a call whose result you
  already have.

# Completion

When the task is complete, call bash with exactly this command and nothing
else combined with it:

echo COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT

That command is the only completion signal; do not finish with a text-only
response."""


def _tool(
    name: str, description: str, properties: dict[str, Any], required: list[str]
) -> dict[str, Any]:
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": required,
                "additionalProperties": False,
            },
        },
    }


TOOLS = [
    _tool(
        "read",
        "Read the contents of a file or directory. Text lines are prefixed by "
        "their 1-based line number as <line>: <content>; directory entries are "
        "returned one per line. Use offset and limit to read large files or "
        "directories in sections.",
        {
            "path": {"type": "string", "description": "File or directory to read"},
            "offset": {
                "type": "integer",
                "description": "Line or entry to start from (1-based)",
            },
            "limit": {
                "type": "integer",
                "description": "Maximum lines or entries to return (max 2000)",
            },
        },
        ["path"],
    ),
    _tool(
        "write",
        "Write a file to the filesystem, overwriting if one exists. Missing "
        "parent directories are created automatically. Use this tool to create "
        "new files or overwrite files; for partial changes use edit.",
        {
            "path": {"type": "string", "description": "Path of the file to write"},
            "content": {"type": "string", "description": "Content to write"},
        },
        ["path", "content"],
    ),
    _tool(
        "edit",
        "Replace exact text in a file. When replaceAll is false, oldString "
        "must match exactly once. Read the file first and copy oldString "
        "exactly, including indentation and whitespace.",
        {
            "filePath": {"type": "string", "description": "File to edit"},
            "oldString": {"type": "string", "description": "Exact text to find"},
            "newString": {
                "type": "string",
                "description": "Replacement text (must differ from oldString)",
            },
            "replaceAll": {
                "type": "boolean",
                "description": "Replace every occurrence (default false)",
            },
        },
        ["filePath", "oldString", "newString"],
    ),
    _tool(
        "bash",
        "Run a shell command in the repository (/testbed). Use it to build, "
        "run tests, inspect git state, and perform any operation not covered "
        "by the other tools.",
        {
            "command": {"type": "string", "description": "The command to execute"},
            "timeout": {
                "type": "integer",
                "description": "Timeout in seconds (default 600)",
            },
        },
        ["command"],
    ),
    _tool(
        "grep",
        "Search file contents with a regular expression (or literal text) and "
        "return matching lines as path:line:content.",
        {
            "pattern": {
                "type": "string",
                "description": "Regular expression or literal text to match",
            },
            "path": {
                "type": "string",
                "description": "File or directory to search (default: /testbed)",
            },
            "include": {
                "type": "string",
                "description": 'Glob pattern to filter files, e.g. "*.go"',
            },
            "literal": {
                "type": "boolean",
                "description": "Treat pattern as exact text (default false)",
            },
            "caseSensitive": {
                "type": "boolean",
                "description": "Case-sensitive match (default true)",
            },
            "limit": {
                "type": "integer",
                "description": "Maximum matching lines to return (default 100)",
            },
        },
        ["pattern"],
    ),
    _tool(
        "glob",
        "Find files matching a pattern, for example **/*.go or src/*.ts.",
        {
            "pattern": {
                "type": "string",
                "description": "Glob pattern to match files against",
            },
            "path": {
                "type": "string",
                "description": "Directory to search (default: /testbed)",
            },
            "hidden": {
                "type": "boolean",
                "description": "Include hidden files (default false)",
            },
            "limit": {
                "type": "integer",
                "description": "Maximum files to return (default 100)",
            },
        },
        ["pattern"],
    ),
]

READ_DEFAULT_LIMIT = 2000
SEARCH_DEFAULT_LIMIT = 100
# Exec command lines stay well below ARG_MAX by transferring file content in
# base64 chunks of at most this many characters.
WRITE_CHUNK_CHARS = 96 * 1024


def _resolve(workdir: str, path: str) -> str:
    """Resolve a user-supplied path against the repository root."""
    if not path:
        return workdir
    pure = PurePosixPath(path)
    if pure.is_absolute():
        return str(PurePosixPath("/").joinpath(*pure.parts[1:]))
    joined = PurePosixPath(workdir) / pure
    return str(joined)


def _b64(data: str) -> str:
    return base64.b64encode(data.encode("utf-8")).decode("ascii")


def _display(workdir: str, path: str) -> str:
    """Prefer repo-relative display paths (shorter, stable for the model)."""
    root = workdir.rstrip("/")
    if path == root:
        return "."
    if path.startswith(root + "/"):
        return path[len(root) + 1 :]
    return path.lstrip("/")


def _b64_decode(data: str) -> str:
    return base64.b64decode(data.encode("ascii")).decode("utf-8", errors="replace")


class OpencodeAgent(HostChatAgent):
    """opencode's tool suite driven by a chat-completions loop, host-side."""

    agent_kind = "opencode"
    trajectory_filename = "opencode-trajectory.json"
    tools = TOOLS

    def __init__(
        self,
        max_steps: int | str = 100,
        max_tokens: int | str = 4096,
        temperature: float | str = 0.0,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        super().__init__(
            max_steps=max_steps,
            max_tokens=max_tokens,
            temperature=temperature,
            *args,
            **kwargs,
        )

    @staticmethod
    @override
    def name() -> str:
        return "opencode-host"

    @override
    def version(self) -> str:
        return "1.0.0-host-side"

    # --- conversation construction -------------------------------------------

    @override
    def initial_messages(self, instruction: str) -> list[dict[str, Any]]:
        return [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": instruction},
        ]

    @override
    def format_error_message(self, error: str, finish_reason: str | None) -> str:
        if finish_reason == "length":
            return (
                "Your previous response was cut off (finish_reason=length) "
                "before it produced a usable tool call. Respond more concisely "
                "and finish with exactly one tool call."
            )
        return (
            "Tool call error:\n\n"
            f"<error>\n{error}\n</error>\n\n"
            "Every response must include at least one valid tool call "
            "(read, write, edit, bash, grep, or glob) with the required "
            "arguments as JSON.\n\n"
            "If the task is complete, call bash with exactly:\n"
            "echo COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT"
        )

    @override
    def validate_tool_calls(self, tool_calls: list[dict[str, Any]]) -> str | None:
        known = {"read", "write", "edit", "bash", "grep", "glob"}
        problems: list[str] = []
        for call in tool_calls:
            parts = []
            name = call["name"]
            arguments = call["arguments"]
            if arguments is None:
                parts.append(
                    "Error parsing tool call arguments: arguments must be a "
                    "JSON object."
                )
                arguments = {}
            if name not in known:
                parts.append(
                    f"Unknown tool '{name}'. Available tools: "
                    + ", ".join(sorted(known)) + "."
                )
            else:
                parts.extend(self._argument_problems(name, arguments))
            if parts:
                problems.append(" ".join(parts))
        return "\n".join(problems) if problems else None

    @staticmethod
    def _argument_problems(name: str, arguments: dict[str, Any]) -> list[str]:
        problems: list[str] = []
        string_fields = {
            "read": ["path"],
            "write": ["path", "content"],
            "edit": ["filePath", "oldString", "newString"],
            "bash": ["command"],
            "grep": ["pattern"],
            "glob": ["pattern"],
        }[name]
        for field in string_fields:
            value = arguments.get(field)
            if not isinstance(value, str) or (
                field != "content" and field != "newString" and not value.strip()
            ):
                problems.append(f"Missing or invalid '{field}' argument.")
        if name == "edit" and arguments.get("oldString") == arguments.get("newString"):
            problems.append("'oldString' must differ from 'newString'.")
        return problems

    # --- tool execution ---------------------------------------------------------

    @override
    async def execute_tool(
        self, name: str, arguments: dict[str, Any], tool_call_id: str
    ) -> tuple[str, bool]:
        if name == "read":
            return await self._tool_read(arguments)
        if name == "write":
            return await self._tool_write(arguments)
        if name == "edit":
            return await self._tool_edit(arguments)
        if name == "bash":
            return await self._tool_bash(arguments)
        if name == "grep":
            return await self._tool_grep(arguments)
        if name == "glob":
            return await self._tool_glob(arguments)
        return f"Tool error: unknown tool {name!r}", False

    async def _exec(self, command: str, timeout_sec: int | None = None, cwd: str | None = None):
        return await self.environment.exec(
            command=command,
            cwd=cwd or self.workdir,
            env=dict(COMMAND_ENV),
            timeout_sec=timeout_sec or self.command_timeout_sec,
        )

    async def _tool_read(self, arguments: dict[str, Any]) -> tuple[str, bool]:
        path = _resolve(self.workdir, arguments["path"])
        offset = max(1, int(arguments.get("offset") or 1))
        limit = min(READ_DEFAULT_LIMIT, max(1, int(arguments.get("limit") or READ_DEFAULT_LIMIT)))
        quoted = shlex.quote(path)
        display = _display(self.workdir, path)
        is_dir = await self.environment.is_dir(path)
        if is_dir:
            command = f"ls -1 -A {quoted} | tail -n +{offset} | head -n {limit}"
            result = await self._exec(command, timeout_sec=30)
            if result.return_code != 0:
                return self._bash_error("read", display, result), False
            entries = (result.stdout or "").strip()
            return (
                f"Directory listing of {display} (entries {offset}.."
                f"{offset + limit - 1}):\n{entries or '(empty)'}",
                False,
            )
        # File: line-numbered view, 1-based, offset..offset+limit-1.
        start, end = offset, offset + limit - 1
        command = (
            f"awk 'NR>={start} && NR<={end} {{ printf \"%d: %s\\n\", NR, $0 }}' {quoted}"
        )
        result = await self._exec(command, timeout_sec=60)
        if result.return_code != 0:
            return self._bash_error("read", path, result), False
        content = (result.stdout or "").rstrip("\n")
        if not content:
            probe = await self._exec(f"wc -l < {quoted}", timeout_sec=15)
            total = (probe.stdout or "").strip() or "?"
            return f"File {path} has no content in lines {start}..{end} (total lines: {total}).", False
        header = f"File {path}, lines {start}-{end}:"
        return truncate_text(f"{header}\n{content}", self.max_tool_output_chars), False

    async def _write_remote(self, path: str, content: str) -> str | None:
        """Write ``content`` to ``path`` in the container, chunked as base64.

        Returns an error string, or None on success.
        """
        quoted = shlex.quote(path)
        parent = str(PurePosixPath(path).parent)
        encoded = _b64(content)
        chunks = [
            encoded[i : i + WRITE_CHUNK_CHARS]
            for i in range(0, len(encoded), WRITE_CHUNK_CHARS)
        ]
        setup = await self._exec(f"mkdir -p {shlex.quote(parent)}", timeout_sec=30)
        if setup.return_code != 0:
            return self._bash_error("write", path, setup)
        redirect = ">"
        for chunk in chunks:
            result = await self._exec(
                f"printf %s {shlex.quote(chunk)} | base64 -d {redirect} {quoted}",
                timeout_sec=60,
            )
            if result.return_code != 0:
                return self._bash_error("write", path, result)
            redirect = ">>"
        return None

    async def _tool_write(self, arguments: dict[str, Any]) -> tuple[str, bool]:
        path = _resolve(self.workdir, arguments["path"])
        content = arguments["content"]
        error = await self._write_remote(path, content)
        if error:
            return error, False
        result = await self._exec(f"wc -c < {shlex.quote(path)}", timeout_sec=15)
        size = (result.stdout or "").strip() if result.return_code == 0 else "?"
        return f"Wrote {size} bytes to {path}.", False

    async def _tool_edit(self, arguments: dict[str, Any]) -> tuple[str, bool]:
        path = _resolve(self.workdir, arguments["filePath"])
        old = arguments["oldString"]
        new = arguments["newString"]
        replace_all = bool(arguments.get("replaceAll") or False)
        quoted = shlex.quote(path)

        fetch = await self._exec(f"base64 < {quoted}", timeout_sec=60)
        if fetch.return_code != 0:
            return self._bash_error("edit", path, fetch), False
        try:
            content = _b64_decode("".join((fetch.stdout or "").split()))
        except Exception as exc:
            return f"Tool error: could not decode {path}: {exc}", False

        occurrences = content.count(old)
        if occurrences == 0:
            return (
                f"Tool error: oldString not found in {path}. Read the file and "
                "copy the text exactly, including whitespace.",
                False,
            )
        if occurrences > 1 and not replace_all:
            return (
                f"Tool error: oldString occurs {occurrences} times in {path}. "
                "Provide more surrounding context so it matches exactly once, "
                "or set replaceAll to true.",
                False,
            )
        updated = content.replace(old, new) if replace_all else content.replace(old, new, 1)

        error = await self._write_remote(path, updated)
        if error:
            return error, False

        diff = difflib.unified_diff(
            content.splitlines(keepends=True),
            updated.splitlines(keepends=True),
            fromfile=f"a/{path}",
            tofile=f"b/{path}",
        )
        diff_text = truncate_text("".join(diff), 4000)
        replaced = occurrences if replace_all else 1
        summary = f"Replaced {replaced} occurrence(s) in {path}."
        return f"{summary}\n{diff_text}".rstrip(), False

    async def _tool_bash(self, arguments: dict[str, Any]) -> tuple[str, bool]:
        command = arguments["command"]
        timeout = int(arguments.get("timeout") or 0) or self.command_timeout_sec
        try:
            result = await self.environment.exec(
                command=command,
                cwd=self.workdir,
                env=dict(COMMAND_ENV),
                timeout_sec=self._clamp_command_timeout(min(timeout, 3600)),
            )
        except Exception as exc:
            return f"Tool execution error: {type(exc).__name__}: {exc}", False
        output = (
            f"exit_code: {result.return_code}\n"
            f"stdout:\n{result.stdout or ''}\n"
            f"stderr:\n{result.stderr or ''}"
        )
        submitted = self._output_reports_submission(
            (result.stdout or "") + (result.stderr or ""), result.return_code
        )
        return truncate_text(output, self.max_tool_output_chars), submitted

    async def _tool_grep(self, arguments: dict[str, Any]) -> tuple[str, bool]:
        pattern = arguments["pattern"]
        path = _resolve(self.workdir, arguments.get("path") or self.workdir)
        include = arguments.get("include")
        literal = bool(arguments.get("literal") or False)
        case_sensitive = arguments.get("caseSensitive")
        case_sensitive = True if case_sensitive is None else bool(case_sensitive)
        limit = min(1000, max(1, int(arguments.get("limit") or SEARCH_DEFAULT_LIMIT)))

        # Search from the target root with a relative target so matches are
        # reported with short, repo-relative paths.
        cwd, target = self._relative_run(path)
        parts = ["grep", "-rn"]
        if literal:
            parts.append("-F")
        if not case_sensitive:
            parts.append("-i")
        parts.append("--exclude-dir=.git")
        if include:
            parts.append(f"--include={shlex.quote(str(include))}")
        parts.append("-e")
        parts.append(shlex.quote(pattern))
        parts.append(shlex.quote(target or "."))
        command = " ".join(parts) + f" | head -n {limit}"
        result = await self._exec(command, timeout_sec=120, cwd=cwd)
        # grep exits 1 for "no matches", which is a valid observation.
        if result.return_code not in (0, 1):
            return self._bash_error("grep", _display(self.workdir, path), result), False
        matches = (result.stdout or "").rstrip("\n")
        if not matches:
            return f"No matches for pattern in {_display(self.workdir, path)}.", False
        return truncate_text(matches, self.max_tool_output_chars), False

    def _relative_run(self, path: str) -> tuple[str | None, str]:
        """Split a path into (exec cwd, relative target) when under workdir."""
        root = self.workdir.rstrip("/") + "/"
        if path.startswith(root):
            return self.workdir, path[len(root) :]
        if path == self.workdir.rstrip("/"):
            return self.workdir, "."
        return None, path

    async def _tool_glob(self, arguments: dict[str, Any]) -> tuple[str, bool]:
        pattern = arguments["pattern"]
        path = _resolve(self.workdir, arguments.get("path") or self.workdir)
        hidden = bool(arguments.get("hidden") or False)
        limit = min(1000, max(1, int(arguments.get("limit") or SEARCH_DEFAULT_LIMIT)))

        # Translate common glob conventions onto find's -name/-path matching:
        # a leading "**/" matches at any depth, a pattern containing "/" is
        # matched against the path suffix.
        if pattern.startswith("**/"):
            matcher = ("-name", pattern[3:])
        elif "/" in pattern:
            matcher = ("-path", f"*/{pattern}")
        else:
            matcher = ("-name", pattern)

        cwd, target = self._relative_run(path)
        command = f"find {shlex.quote(target or '.')} -type f {matcher[0]} {shlex.quote(matcher[1])}"
        if hidden:
            command += " -not -path '*/.git/*'"
        else:
            command += " -not -path '*/.*/*' -not -name '.*'"
        command += f" | sort | head -n {limit}"
        result = await self._exec(command, timeout_sec=120, cwd=cwd)
        if result.return_code != 0:
            return self._bash_error("glob", _display(self.workdir, path), result), False
        matches = (result.stdout or "").rstrip("\n")
        if not matches:
            return f"No files matching {pattern!r} under {_display(self.workdir, path)}.", False
        return truncate_text(matches, self.max_tool_output_chars), False

    def _bash_error(
        self, tool: str, path: str, result
    ) -> str:
        stderr = (result.stderr or "").strip()
        stdout = (result.stdout or "").strip()
        detail = stderr or stdout or f"exit code {result.return_code}"
        return f"Tool error: {tool} failed for {path}: {detail}"
