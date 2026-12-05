#!/usr/bin/env bash
# Load the variables in .env into your current terminal (macOS/Linux/Git Bash).
# Use:  source scripts/set_env.sh      (do not run it as ./set_env.sh)
set -a
source "$(dirname "${BASH_SOURCE[0]}")/../.env"
set +a
echo "Loaded .env into this terminal."
