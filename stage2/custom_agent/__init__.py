"""Custom Harbor agent package for this SWE-MERA Stage 2 submission."""

from __future__ import annotations

__all__ = ["ReactBashAgent"]


def __getattr__(name: str):
    if name == "ReactBashAgent":
        from custom_agent.react_bash_agent import ReactBashAgent

        return ReactBashAgent
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
