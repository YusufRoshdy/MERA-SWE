"""Pinned Linux agent installation command."""
INSTALL = r'''set -euo pipefail
if ! command -v uv >/dev/null 2>&1; then
  curl --retry 10 --retry-all-errors --retry-delay 5 --connect-timeout 20 --max-time 300 -LsSf https://astral.sh/uv/install.sh | sh
fi
export PATH="$HOME/.local/bin:$PATH"
if ! grep -q 'export PATH="$HOME/.local/bin:$PATH"' "$HOME/.bashrc" 2>/dev/null; then
  echo 'export PATH="$HOME/.local/bin:$PATH"' >> "$HOME/.bashrc"
fi
export UV_HTTP_RETRIES=15 UV_HTTP_TIMEOUT=60 UV_CONCURRENT_DOWNLOADS=2
uv tool install --python 3.12.11 mini-swe-agent==2.4.6 --with litellm==1.98.0 --with openai==2.54.0 --with orjson --with fastapi --constraint /tmp/mera-agent-constraints.txt
mini-swe-agent --help
tool_root=$(uv tool dir)
for check in 1 2 3; do
  "$tool_root/mini-swe-agent/bin/python" -c 'import sys; from minisweagent.models.litellm_response_model import LitellmResponseModel; from importlib.metadata import version; assert sys.version_info[:3] == (3,12,11); assert version("litellm") == "1.98.0"; assert version("openai") == "2.54.0"; print("Responses model import OK")'
done
'''
