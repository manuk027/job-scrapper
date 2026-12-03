#!/usr/bin/env bash
# Quick launcher for Multi-Platform Job Hunter

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PYTHONPATH="$DIR/libs:$PYTHONPATH"

python3 "$DIR/job_hunter.py" "$@"
