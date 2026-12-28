#!/usr/bin/env bash
# Reference answer. authoring/README.md describes how it follows from the images.
set -euo pipefail
workspace="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "$workspace"
cat > "$workspace/answer.json" <<'EOF'
{
  "matches": {
    "q01": "T21",
    "q02": "T30",
    "q03": "T06",
    "q04": "T13",
    "q05": "T02",
    "q06": "T06",
    "q07": "T09",
    "q08": "T23",
    "q09": "T24",
    "q10": "T19",
    "q11": "T31",
    "q12": "T26",
    "q13": "T12",
    "q14": "T01",
    "q15": "T22",
    "q16": "T19",
    "q17": "T11",
    "q18": "T18",
    "q19": "T20",
    "q20": "T01",
    "q21": "T12",
    "q22": "T15",
    "q23": "T24",
    "q24": "T15",
    "q25": "T20",
    "q26": "T32",
    "q27": "T09",
    "q28": "T11",
    "q29": "T29",
    "q30": "T07",
    "q31": "T23",
    "q32": "T25",
    "q33": "T30",
    "q34": "T02",
    "q35": "T14",
    "q36": "T10",
    "q37": "T31",
    "q38": "T22",
    "q39": "T02",
    "q40": "T14",
    "q41": "T08",
    "q42": "T10"
  }
}
EOF
