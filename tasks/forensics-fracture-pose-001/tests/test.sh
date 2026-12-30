#!/bin/bash
set -eu
workspace="${VLE_WORKSPACE_DIR:-/workspace}"
log="${VLE_LOG_DIR:-/logs/verifier}"
mkdir -p "$log"
"${VLE_PYTHON:-python3}" "$(dirname "$0")/evaluate.py" "$workspace/answer.json" "$log"
test -s "$log/reward.txt"
test -s "$log/report.json"
