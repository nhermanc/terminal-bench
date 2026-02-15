#!/bin/bash
set -e

# Ensure HOME is set (needed for uv installer)
export HOME="${HOME:-/root}"

# Install curl if not present
if ! command -v curl &> /dev/null; then
    apt-get update && apt-get install -y curl
fi

# Install uv
curl -LsSf https://astral.sh/uv/0.9.5/install.sh | sh

# Add uv to PATH (source the env file or add directly)
if [ -f "$HOME/.local/bin/env" ]; then
    source "$HOME/.local/bin/env"
else
    # Fallback: add directly to PATH
    export PATH="$HOME/.local/bin:$PATH"
fi

# Create logs directory
mkdir -p /logs/verifier

# Run pytest - capture exit code without triggering set -e
set +e
uvx \
  -p 3.12 \
  -w pytest==8.4.1 \
  -w pytest-json-ctrf==0.3.5 \
  pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA
PYTEST_EXIT=$?
set -e

# Write reward based on test result
if [ $PYTEST_EXIT -eq 0 ]; then
  echo 1 > /logs/verifier/reward.txt
else
  echo 0 > /logs/verifier/reward.txt
fi
