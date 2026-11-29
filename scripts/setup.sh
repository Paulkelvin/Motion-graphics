#!/usr/bin/env bash
# Rebuilds the analysis toolchain in a fresh container (the sandbox is ephemeral).
set -euo pipefail
cd "$(dirname "$0")/.."
[ -d .venv ] || python3 -m venv .venv
. .venv/bin/activate
pip install -q --upgrade pip
pip install -q torch torchaudio --index-url https://download.pytorch.org/whl/cpu
pip install -q -r requirements.txt
(cd remotion-app && npm install --silent)
echo "setup ok"
