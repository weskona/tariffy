#!/usr/bin/env bash
# Decide whether the validation of a commit is done: reads check runs as one JSON object per line
# ({"name":..., "status":..., "conclusion":...}) on stdin and prints success, pending or failure.
# Usage: validation-status.sh [required check names...]   (default: the jobs of validate.yml)
#
#   failure - one of the required checks ended without success
#   pending - a required check is missing or still running
#   success - every required check completed successfully
# Other checks (for example the release job itself) are ignored.
set -euo pipefail

if [ "$#" -gt 0 ]; then
  required=("$@")
else
  required=("Validate HACS" "Hassfest" "Tests" "Ruff" "Test release scripts")
fi
required_json="$(printf '%s\n' "${required[@]}" | jq -R . | jq -s .)"

jq -rs --argjson required "$required_json" '
  . as $runs
  | [ $required[] as $name | [ $runs[] | select(.name == $name) ] ] as $per
  | if any($per[]; any(.[]; .status == "completed" and (.conclusion | IN("success", "skipped", "neutral") | not))) then "failure"
    elif any($per[]; length == 0 or any(.[]; .status != "completed")) then "pending"
    else "success" end'
