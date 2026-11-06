"""The evaluator's fixed entry point: custom_agent.react_bash_agent:ReactBashAgent.

This submission runs the host-side opencode agent (opencode's tool suite
re-implemented to run in Harbor's host process; see opencode_agent.py); the
class is re-exported under the name required by example_stage2/run.sh.
"""

from custom_agent.opencode_agent import OpencodeAgent as ReactBashAgent

__all__ = ["ReactBashAgent"]
