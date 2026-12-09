#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
command -v uv >/dev/null || { printf '%s\n' 'Install uv before running setup.' >&2; exit 1; }
git submodule update --init --recursive
uv sync --locked
uv run --locked mera-swe doctor --offline
printf '%s\n' 'Setup complete. Copy .env.example to .env and add your credentials.'
