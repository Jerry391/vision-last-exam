#!/usr/bin/env bash
# Reference answer. authoring/README.md describes where it comes from.
set -euo pipefail
workspace="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "$workspace"
cat > "$workspace/answer.json" <<'EOF'
{
  "spots": {
    "q01": "c",
    "q02": "e",
    "q03": "d",
    "q04": "f",
    "q05": "c",
    "q06": "a",
    "q07": "d",
    "q08": "b",
    "q09": "e",
    "q10": "f",
    "q11": "a",
    "q12": "b",
    "q13": "f",
    "q14": "e",
    "q15": "a",
    "q16": "e",
    "q17": "b",
    "q18": "b",
    "q19": "d",
    "q20": "b",
    "q21": "b",
    "q22": "e",
    "q23": "a",
    "q24": "e",
    "q25": "d",
    "q26": "a",
    "q27": "d",
    "q28": "a",
    "q29": "b",
    "q30": "c",
    "q31": "e",
    "q32": "c"
  }
}
EOF
